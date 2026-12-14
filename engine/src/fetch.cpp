#include <curl/curl.h>
#include <openssl/evp.h>
#include <sys/file.h>
#include <fcntl.h>
#include <cctype>
#include <sys/prctl.h>
#include <unistd.h>

#include <algorithm>
#include <array>
#include <charconv>
#include <chrono>
#include <csignal>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <memory>
#include <stdexcept>
#include <string>

namespace {
using namespace std::chrono_literals;
using Clock = std::chrono::steady_clock;
namespace fs = std::filesystem;

struct FileLock {
    int fd;
    explicit FileLock(const std::string& path)
        : fd(open(path.c_str(), O_CREAT | O_RDWR | O_NOFOLLOW, 0600)) {
        if (fd < 0 || flock(fd, LOCK_EX | LOCK_NB)) {
            if (fd >= 0) close(fd);
            throw std::runtime_error("busy");
        }
    }
    FileLock(const FileLock&) = delete;
    FileLock& operator=(const FileLock&) = delete;
    ~FileLock() { close(fd); }
};

// Local recovery hints only. The trusted whole-file hash still gates publication.
class Checkpoints {
    static constexpr size_t block = 128 * 1024;
    using Hash = std::array<unsigned char,32>;
    std::array<char, block> buffer{};
    size_t filled{};
    std::ofstream records;

    Hash hash() const {
        Hash result{};
        if (!EVP_Digest(buffer.data(), buffer.size(), result.data(), nullptr,
                        EVP_sha256(), nullptr))
            throw std::runtime_error("hash_block");
        return result;
    }

public:
    std::string path;

    long long restore(const std::string& file, long long length) {
        std::ifstream data(file, std::ios::binary);
        std::ifstream log(path, std::ios::binary);
        if (!data) throw std::runtime_error("storage");
        long long good = 0;
        while (length - good >= static_cast<long long>(block)) {
            Hash expected{};
            if (!log.read(reinterpret_cast<char*>(expected.data()), expected.size()))
                break;
            if (!data.read(buffer.data(), block)) throw std::runtime_error("storage");
            if (expected != hash()) break;
            good += static_cast<long long>(block);
        }
        if (length - good >= static_cast<long long>(block)) {
            // A corrupted block or torn checkpoint invalidates this suffix.
            data.close();
            fs::resize_file(file, static_cast<uintmax_t>(good));
            return good;
        }
        filled = static_cast<size_t>(length - good);
        if (filled && !data.read(buffer.data(), static_cast<std::streamsize>(filled)))
            throw std::runtime_error("storage");
        return length;
    }

    void begin(long long offset) {
        if (!offset) {
            filled = 0;
            fs::remove(path);
        } else if (fs::exists(path)) {
            fs::resize_file(path, static_cast<uintmax_t>(offset) / block * sizeof(Hash));
        }
        records.open(path, std::ios::binary | std::ios::app);
        if (!records) throw std::runtime_error("storage");
    }

    void update(const char* bytes, size_t n, std::ofstream& data) {
        while (n) {
            auto take = std::min(n, block - filled);
            std::copy_n(bytes, take, buffer.data() + filled);
            filled += take;
            bytes += take;
            n -= take;
            if (filled == block) {
                const auto result = hash();
                data.flush();
                records.write(reinterpret_cast<const char*>(result.data()), result.size()).flush();
                if (!data || !records) throw std::runtime_error("storage");
                filled = 0;
            }
        }
    }
};

long long number(std::string_view s) {
    long long n{};
    const auto [p, error] = std::from_chars(s.data(), s.data() + s.size(), n);
    if (error != std::errc{} || p != s.data() + s.size() || n < 0)
        throw std::runtime_error("invalid_number");
    return n;
}

bool strong(const std::string& tag) {
    return tag.size() >= 2 && tag.size() <= 512 && tag.front() == '"' &&
           tag.back() == '"' && std::all_of(tag.begin()+1, tag.end()-1,
               [](unsigned char c){ return c >= 33 && c != 34 && c != 127; });
}

std::string digest(const std::string& path) {
    std::ifstream input(path, std::ios::binary);
    std::unique_ptr<EVP_MD_CTX, decltype(&EVP_MD_CTX_free)> ctx(EVP_MD_CTX_new(), EVP_MD_CTX_free);
    if (!ctx || !EVP_DigestInit_ex(ctx.get(), EVP_sha256(), nullptr))
        throw std::runtime_error("hash_init");
    std::array<char, 65536> buf{};
    while (input.read(buf.data(), buf.size()) || input.gcount()) {
        if (!EVP_DigestUpdate(ctx.get(), buf.data(), static_cast<size_t>(input.gcount())))
            throw std::runtime_error("hash_update");
    }
    std::array<unsigned char, 32> hash{};
    if (!input.eof() || !EVP_DigestFinal_ex(ctx.get(), hash.data(), nullptr))
        throw std::runtime_error("hash_read");
    std::string hex;
    for (const auto b : hash) {
        hex += "0123456789abcdef"[b >> 4];
        hex += "0123456789abcdef"[b & 15];
    }
    return hex;
}

struct Attempt {
    Checkpoints checkpoints;
    std::string path, meta, validator, tag, range, error;
    long long total{}, position{}, received{}, length{-1}, status{};
    bool accepted{};
    std::ofstream output;
    Clock::time_point last{};

    void progress() {
        std::cout << "bytes " << position << ' ' << received << std::endl;
        last = Clock::now();
    }

    void begin_body() {
        if (status < 200) return;
        if (status == 206) {
            const auto expected = "bytes " + std::to_string(position) + "-" +
                std::to_string(total - 1) + "/" + std::to_string(total);
            if (!position || range != expected || tag != validator)
                throw std::runtime_error("invalid_range");
        } else if (status == 200 && range.empty()) {
            // The origin may legally ignore Range. Never append that response.
            position = 0;
        } else {
            throw std::runtime_error("http_" + std::to_string(status));
        }
        if (length != -1 && length != total - position)
            throw std::runtime_error("invalid_length");
        if (!position) fs::remove(meta);
        output.open(path, std::ios::binary | (position ? std::ios::app : std::ios::trunc));
        if (!output) throw std::runtime_error("storage");
        checkpoints.begin(position);
        if (!position && strong(tag)) {
            std::ofstream file(meta);
            file << tag << '\n';
            file.close();
            if (!file) throw std::runtime_error("storage");
        }
        accepted = true;
        progress();
    }

    void header(std::string line) {
        if (line.starts_with("HTTP/")) {
            const auto space = line.find(' ');
            status = number(line.substr(space + 1, 3));
            length = -1;
            tag.clear();
            range.clear();
        } else if (line == "\r\n") {
            begin_body();
        } else if (const auto colon = line.find(':'); colon != std::string::npos) {
            auto key = line.substr(0, colon);
            std::transform(key.begin(), key.end(), key.begin(),
                [](unsigned char c){ return static_cast<char>(std::tolower(c)); });
            auto value = line.substr(colon + 1);
            value.erase(0, value.find_first_not_of(" \t"));
            value.erase(value.find_last_not_of("\r\n \t") + 1);
            if (key == "etag") tag = value;
            if (key == "content-range") range = value;
            if (key == "content-length") length = number(value);
            if (key == "content-encoding" && value != "identity")
                throw std::runtime_error("encoded_body");
        }
    }
};

size_t headers(char* data, size_t size, size_t count, void* context) noexcept {
    auto& job = *static_cast<Attempt*>(context);
    try {
        if (!job.accepted) job.header(std::string(data, size * count));
        return size * count;
    } catch (const std::exception& e) {
        job.error = e.what();
        return 0;
    }
}

size_t body(char* data, size_t size, size_t count, void* context) noexcept {
    auto& job = *static_cast<Attempt*>(context);
    const auto n = static_cast<long long>(size * count);
    job.received += n;
    if (!job.accepted || n > job.total - job.position) {
        job.error = "oversized_body";
        return 0;
    }
    if (!job.output.write(data, n)) {
        job.error = "storage";
        return 0;
    }
    try {
        job.checkpoints.update(data, size * count, job.output);
    } catch (const std::exception& e) {
        job.error = e.what();
        return 0;
    }
    job.position += n;
    if (Clock::now() - job.last > 200ms) job.progress();
    return size * count;
}

void transfer(Attempt& job, const std::string& url, long chunk, curl_off_t limit) {
    std::unique_ptr<CURL, decltype(&curl_easy_cleanup)> handle(curl_easy_init(), curl_easy_cleanup);
    if (!handle) throw std::runtime_error("curl_init");
    const auto set = [&](CURLoption option, auto value) {
        if (curl_easy_setopt(handle.get(), option, value) != CURLE_OK)
            throw std::runtime_error("curl_option");
    };
    std::unique_ptr<curl_slist, decltype(&curl_slist_free_all)> list(nullptr, curl_slist_free_all);
    if (job.position && job.position < job.total && strong(job.validator)) {
        set(CURLOPT_RANGE, (std::to_string(job.position) + "-").c_str());
        list.reset(curl_slist_append(nullptr, ("If-Range: " + job.validator).c_str()));
        if (!list) throw std::runtime_error("headers");
        set(CURLOPT_HTTPHEADER, list.get());
    } else {
        job.position = 0;
    }
    set(CURLOPT_URL, url.c_str());
    set(CURLOPT_PROTOCOLS_STR, "http,https");
    set(CURLOPT_PROXY, "");
    set(CURLOPT_CONNECTTIMEOUT, 10L);
    set(CURLOPT_LOW_SPEED_LIMIT, 1L);
    set(CURLOPT_LOW_SPEED_TIME, 30L);
    set(CURLOPT_MAX_RECV_SPEED_LARGE, limit);
    set(CURLOPT_BUFFERSIZE, chunk);
    set(CURLOPT_HEADERFUNCTION, headers);
    set(CURLOPT_HEADERDATA, &job);
    set(CURLOPT_WRITEFUNCTION, body);
    set(CURLOPT_WRITEDATA, &job);
    const auto result = curl_easy_perform(handle.get());
    if (job.output.is_open()) job.output.close();
    job.progress();
    if (!job.error.empty()) throw std::runtime_error(job.error);
    if (result != CURLE_OK || !job.accepted || job.position != job.total)
        throw std::runtime_error("incomplete");
    if (!job.output) throw std::runtime_error("storage");
}
} // namespace

int fetch(char* argv[]) try {
    const auto parent = getppid();
    if (prctl(PR_SET_PDEATHSIG, SIGTERM) || getppid() != parent || parent == 1) return 1;
    Attempt job;
    const std::string id = argv[2];
    job.total = number(argv[3]);
    const auto chunk = number(argv[4]);
    const auto limit = number(argv[5]);
    if (id.size() != 64 || id.find_first_not_of("0123456789abcdef") != std::string::npos ||
        chunk < 1024 || chunk > 524288) return 2;
    job.path = id + ".part";
    job.meta = id + ".etag";
    job.checkpoints.path = id + ".chunks";
    for (const auto& path : {job.path, job.meta, job.checkpoints.path, id + ".lock"}) {
        if (fs::is_symlink(path) || (fs::exists(path) &&
            (!fs::is_regular_file(path) || fs::hard_link_count(path) != 1)))
            throw std::runtime_error("unsafe_path");
    }
    const FileLock lock(id + ".lock");
    std::string url;
    if (!std::getline(std::cin, url) || url.size() > 4096) return 2;
    if (fs::exists(job.path)) job.position = static_cast<long long>(fs::file_size(job.path));
    std::ifstream meta(job.meta);
    std::getline(meta, job.validator);
    if (job.position > 0 && job.position < job.total && strong(job.validator)) {
        job.position = job.checkpoints.restore(job.path, job.position);
    }
    if (!fs::exists(job.path) || job.position != job.total) {
        if (curl_global_init(CURL_GLOBAL_DEFAULT)) return 1;
        struct Cleanup { ~Cleanup() { curl_global_cleanup(); } } cleanup;
        transfer(job, url, static_cast<long>(chunk), static_cast<curl_off_t>(limit));
    }
    if (digest(job.path) != id) throw std::runtime_error("checksum");
    std::cout << "verified\n";
    return 0;
} catch (const std::exception& e) {
    std::cout << "error " << e.what() << '\n';
    return 1;
}
