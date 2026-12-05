"""A tiny HTML tree on the stdlib parser, enough to query rendered pages in tests."""

from html.parser import HTMLParser

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "wbr"}


class Node:
    def __init__(self, tag: str, attrs, parent: Node | None = None):
        self.tag = tag
        self.attrs = dict(attrs)
        self.parent = parent
        self.children: list[Node | str] = []

    def iter(self, tag: str | None = None):
        for child in self.children:
            if isinstance(child, Node):
                if tag is None or child.tag == tag:
                    yield child
                yield from child.iter(tag)

    def elements(self, tag: str):
        """Direct element children with this tag."""
        return [c for c in self.children if isinstance(c, Node) and c.tag == tag]

    def text(self) -> str:
        return "".join(
            ("\n" if c.tag == "br" else c.text()) if isinstance(c, Node) else c
            for c in self.children
        )

    def by_id(self, element_id: str) -> Node:
        node = next((n for n in self.iter() if n.attrs.get("id") == element_id), None)
        assert node is not None, f"no element with id={element_id!r}"
        return node

    def has_ancestor(self, other: Node) -> bool:
        node = self.parent
        while node is not None:
            if node is other:
                return True
            node = node.parent
        return False


class _Builder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("#root", [])
        self.current = self.root

    def handle_starttag(self, tag, attrs):
        node = Node(tag, attrs, self.current)
        self.current.children.append(node)
        if tag not in VOID:
            self.current = node

    def handle_startendtag(self, tag, attrs):
        self.current.children.append(Node(tag, attrs, self.current))

    def handle_endtag(self, tag):
        node = self.current
        while node is not self.root and node.tag != tag:
            node = node.parent
        if node is not self.root:
            self.current = node.parent

    def handle_data(self, data):
        self.current.children.append(data)


def parse(html: str) -> Node:
    builder = _Builder()
    builder.feed(html)
    builder.close()
    return builder.root


def norm(text: str) -> str:
    """Collapse whitespace; the tree already decoded entities like &#x27;."""
    return " ".join(text.split())
