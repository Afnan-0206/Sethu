#include <iostream>
#include <string_view>

int fetch(char* argv[]);

int main(int argc, char* argv[]) {
    if (argc == 6 && std::string_view{argv[1]} == "--worker") {
        return fetch(argv);
    }
    constexpr std::string_view usage = "Usage: sethu-engine --version | --help\n";

    if (argc == 2) {
        const std::string_view option{argv[1]};
        if (option == "--version") {
            std::cout << "sethu-engine " << SETHU_VERSION << '\n';
            return 0;
        }
        if (option == "--help") {
            std::cout << usage;
            return 0;
        }
    }

    std::cerr << usage;
    return 2;
}
