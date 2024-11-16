class Retriever:
    # TODO: graph type
    def __init__(self, graph):
        self.graph = graph

    # TODO: write recursive for now. Maybe revert to iterative later
    # TODO: query/project type
    def retrieve(self, query: str) -> list[str]:
        # get root node
        # recursively retrieve nodes
        raise NotImplementedError()
    
    # TODO: node type
    def _retrieve_recursive(self, query: str, node) -> list[str]:
        # add to visited set
        # if is leaf, use the contents of this node
        # check all neighbors via outgoing edges
        # if neighbor is sufficiently related to query, recurse
        # return all results
        raise NotImplementedError()
