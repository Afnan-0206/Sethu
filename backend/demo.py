"""Small original study guides. Long fixture files contain generated practice sets."""

from hashlib import sha256

from .fixture import Origin
from .store import Store

LESSONS = [
    (
        "Computer networks",
        "Networks",
        "A router selects the next hop using a destination prefix. TCP orders a byte stream and retransmits missing data. HTTP defines messages conveyed over a transport.",
        "A link moves {a} megabits per second. How many seconds are needed for {b} decimal megabytes? Ignore overhead.",
        "8 × file size / link speed",
    ),
    (
        "CPU scheduling",
        "Operating systems",
        "How does a computer decide which program runs first? A scheduler picks a runnable process. Round robin rotates through runnable processes. Shortest job first can starve long jobs.",
        "Jobs A and B arrive at time zero. A needs {a} ms and B needs {b} ms. Compare their average wait under shortest job first and FCFS.",
        "Each mean equals half the first job's runtime.",
    ),
    (
        "Graph algorithms",
        "Algorithms",
        "Represent a graph using adjacency lists. Breadth-first search finds shortest paths in unweighted graphs by visiting vertices in increasing distance from the source.",
        "A connected graph has {b} vertices and {c} edges. How many edges remain outside a spanning tree?",
        "Subtract the number of vertices minus one from the edge count.",
    ),
    (
        "Database indexing",
        "Databases",
        "A B-tree groups sorted keys into pages. An index can reduce page reads but also increases the cost of writes. Test query plans on representative distributions.",
        "A page fits {a} rows. How many pages hold {b} rows if each page is tightly packed?",
        "Round the ratio of rows to capacity up to an integer.",
    ),
    (
        "Memory management",
        "Operating systems",
        "A virtual address names a page and an offset. Translation maps the virtual page to a physical frame. LRU replacement removes the least recently used page.",
        "An address space has {b} pages. Each page occupies {a} KiB. What is the total size in bytes?",
        "Multiply both quantities by 1024.",
    ),
    (
        "Probability for ML",
        "Mathematics",
        "Conditional probability measures the chance of an event given another. A prediction model must be tested on data that was unavailable during training.",
        "A sample has {a} positive and {b} negative observations. Estimate the positive class prior.",
        "Divide positive count by total observations.",
    ),
    (
        "HTTP & caching",
        "Networks",
        "The ETag identifies a representation. A range request can save bytes after an interruption. Validate the returned range and the identity of the resource before appending.",
        "A transfer of {c} MB stopped after {a} MB. How many bytes can resumption save compared with restarting?",
        "The saved payload equals the reusable prefix size in decimal bytes.",
    ),
    (
        "Dynamic programming",
        "Algorithms",
        "Reuse solutions to overlapping subproblems. In the knapsack problem each state represents a prefix of items and a remaining capacity.",
        "There are {a} items and capacity {b}. How many cells does a full DP table need including base cases?",
        "Multiply the item count plus one by the capacity plus one.",
    ),
    (
        "Linear algebra",
        "Mathematics",
        "Matrix shape determines which products exist. Multiplying an m by k matrix by a k by n matrix produces an m by n result.",
        "Matrix A has shape {a} by {b}. Matrix B has shape {b} by {c}. Count the scalars in the output.",
        "Multiply the outer dimensions.",
    ),
]


def seed(s: Store) -> Origin:
    files = {}
    for i, (title, cat, summary, question, hint) in enumerate(LESSONS):
        text = f"{title.upper()}\nSETHU · Practice edition\n\n{summary}\n\nPRACTICE\n\n"
        text += "\n".join(
            f"{j}. " + question.format(a=2 + j % 17, b=20 + j % 193, c=250 + j % 563)
            for j in range(1, (12 if i < 3 else 2800 + i * 360))
        )
        files[f"/{i}"] = (text + "\n\nHint: " + hint + "\n").encode()
    origin = Origin(files, delay=0.1)
    for i, (title, cat, *_) in enumerate(LESSONS):
        data = files[f"/{i}"]
        key = sha256(data).hexdigest()
        s.approve(
            key,
            title,
            cat,
            "text/plain",
            "SETHU · Original demonstration material",
            len(data),
            origin.url + f"/{i}",
        )
        if i < 3 and s.get(key)["status"] == "available":
            s.reserve(key)
            s.path(key, ".part").write_bytes(data)
            s.publish(key)
    return origin
