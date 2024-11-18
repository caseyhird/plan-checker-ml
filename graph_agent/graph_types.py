from enum import Enum

class NodeType(Enum):
    SECTION = 0
    CONTENT = 1
    DEFINITION = 2

class EdgeType(Enum):
    HIERARCHY = 0 # From section to subsection
    CONTENT = 1 # From section to content
    REFERENCE = 2 # From content to section or content
    DEFINITION = 3 # From content to definition
