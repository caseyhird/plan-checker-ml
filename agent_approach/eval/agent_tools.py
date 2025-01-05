from typing import Callable
import json  
from agent_approach.codes_tree import CodesTree
from agent_approach.code_options import Code, get_code_info
from agent_approach.vector_store import VectorStore
import requests
import os
class AgentTools:
    def __init__(self, code: Code):
        code_info = get_code_info(code)
        self.dictionary = json.load(open(code_info.dictionary_path)) if code_info.dictionary_path else None
        self.codes_tree = CodesTree(code)
        self.vector_store = VectorStore(code) if code_info.vector_store_path and code_info.vector_store_collection_name else None
        
    def get_tools(self) -> list[Callable]:
        tools = [self.get_section_contents, self.view_section_children, self.view_section_path, self.view_root_section]
        if self.dictionary:
            tools.append(self.get_dictionary_definition)
        if self.vector_store:
            tools.append(self.embedding_search)
        return tools

    def embedding_search(self, query: str, top_n: int = 20) -> str:
        """
        Find the top N sections by content embedding similarity.

        Args:
            query: The query to search for. This will be embedded and compared to the section contents.
            top_n: The number of sections to return.
        """
        search_results = self.vector_store.search(query, top_n)
        ids = [result.metadata["id"] for result in search_results]
        return self._view_path(ids)

    def string_find(self, pattern: str, subtree_root: str, top_n: int = 20) -> str:
        """
        Find the top N sections in the code that contain the given pattern the most times.
        Args:
            pattern: The pattern to search for.
            subtree_root: The root of the subtree to search in.
            top_n: The number of sections to return.
        Returns:
            A string containing the top N sections that match the pattern.
        """
        results = []
        for id in self.codes_tree.get_node_descendants(subtree_root):
            node_data = self.codes_tree.get_node_data(id)
            count = node_data.text.count(pattern) + node_data.title.count(pattern)
            if count > 0:
                results.append((count, id))
        results.sort(key=lambda x: x[0], reverse=True)
        return self._view_path([id for _, id in results[:top_n]])

    def _view_path(self, ids: list[str]) -> str:
        results = []
        for id in ids:
            title = self.codes_tree.get_node_data(id).title
            path = " --> ".join(self._get_section_path(id))
            results.append(f"{id}: {title}\nPath: {path}")
        return "\n".join(results)

    def get_section_contents(self, section_id: str) -> str:
        """
        Get the contents of a section, including any title, text, table, or image in this section, plus references to any children.
        
        Args:
            section_id: The ID of the section to get the contents of.
            Articles can be searched with id="ARTICLE.<num>" (e.g. "ARTICLE.1"), sections or subsections can be searched with id="<num>" or "<num>.<letter>" (e.g. "124", "124.1", "124.2.a")
            Tables can be searched with id="<num>.table.<num>" (e.g. "124.table.1") and images with id="<num>.image.<num>" (e.g. "124.image.1")
        """
        # TODO: only show parts that should exist in the section
        # TODO: maybe show children/descendants too?
        node = self.codes_tree.get_node_data(section_id)
        id_str = f"ID: {section_id}"
        title_str = f"Title: {node.title}" if node.title != '' else None
        text_str = f"Text: {node.text}" if node.text != '' else None
        table_str = f"Table: {node.table}" if node.table != '' else None
        image_str = f"Image: {node.image}" if node.image != '' else None
        children = self.view_section_children(section_id)
        children_str = f"Children: {children}" if children != '' else None
        return "\n".join(filter(lambda x: x is not None, [id_str, title_str, text_str, table_str, image_str, children_str]))

    def view_section_children(self, section_id: str) -> str:
        """
        For the graph-structured planning code, get the id and title of each child of a section.
        
        Args:
            section_id: The ID of the section to get the children of, e.g. 124, 125.1, 324.2.a, etc.
        """
        children = self.codes_tree.get_node_children(section_id)
        results = []
        for child in sorted(children):
            title = self.codes_tree.get_node_data(child).title
            if title == '':
                title = 'No title'
            results.append(f"{child}: {title}")
        return "\n".join(results)

    def view_section_descendants(self, section_id: str) -> str:
        """
        For the graph-structured planning code, get the id and title of each descendant of a section.
        
        Args:
            section_id: The ID of the section to get the descendants of, e.g. 124, 125.1, 324.2.a, etc.
        """
        descendants = self.codes_tree.descendants(section_id)
        return "\n".join(f"{descendant}: {self.codes_tree.get_node_data(descendant).title}" for descendant in descendants)

    def _get_section_path(self, section_id: str) -> list[str]:
        path = self.codes_tree.get_node_path(section_id)
        steps = []
        for i in range(len(path)):
            node_id = path[i]
            node_title = self.codes_tree.get_node_data(node_id).title
            if node_title == '':
                node_title = 'No title'
            steps.append(f"{node_id}: {node_title}")
        return steps

    def view_section_path(self, section_id: str) -> str:
        """
        Get the id and title of each section in the path from the root to the given section.
        
        Args:
            section_id: The ID of the section to get the path to, e.g. 124, 125.1, 324.2.a, etc.
        """
        return "\n".join(self._get_section_path(section_id))

    def view_root_section(self) -> str:
        """
        Get the id and title of the root section.
        """
        node_title = self.codes_tree.get_node_data(self.codes_tree.root_node_id).title
        return f"{self.codes_tree.root_node_id}: {node_title}"

    def get_dictionary_definition(self, term: str) -> str:
        """
        Gets the definition of a term from the SF Planning Code dictionary.
        
        Args:
            term: The term to get the definition of.
        
        Returns:
            The definition of the term, or "" if the term is not found.
        """
        return self.dictionary.get(term, "")

    def internet_search(self, query: str, top_n: int = 5) -> str:
        """
        Perform an internet search using Google Custom Search API.
        
        Args:
            query: The search query.
            top_n: The number of top results to return.
            
        Returns:
            A string containing the search results.
        """
        api_key = os.getenv("GOOGLE_API_KEY")
        cx = os.getenv("GOOGLE_SEARCH_ENGINE_ID")
        endpoint = "https://www.googleapis.com/customsearch/v1"
        params = {
            "key": api_key,
            "cx": cx,
            "q": query,
            "num": min(top_n, 10),  # API allows a maximum of 10 results per request
        }
        
        try:
            response = requests.get(endpoint, params=params)
            response.raise_for_status()
            results = response.json().get("items", [])
            
            if not results:
                return "No results found."
            
            # Format results
            formatted_results = []
            for result in results:
                title = result.get("title", "No title")
                url = result.get("link", "No URL")
                snippet = result.get("snippet", "No snippet available")
                formatted_results.append(f"Title: {title}\nURL: {url}\nSnippet: {snippet}\n")
            
            return "\n".join(formatted_results)
        
        except requests.RequestException as e:
            return f"Error during search: {e}"
