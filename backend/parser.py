from dataclasses import dataclass
from typing import Optional, Set

from lxml import etree


@dataclass
class ParserResult:
    success: bool
    markdown: str


def _get_local_name(node: etree._Element) -> str:
    return etree.QName(node).localname


def _find_direct_child(parent: etree._Element, local_name: str) -> Optional[etree._Element]:
    for child in parent:
        if _get_local_name(child) == local_name:
            return child
    return None


def _find_first_descendant(parent: etree._Element, local_name: str) -> Optional[etree._Element]:
    for node in parent.iter():
        if _get_local_name(node) == local_name:
            return node
    return None


def _extract_name(root: etree._Element, fallback: str) -> str:
    name_node = _find_direct_child(root, "Name")
    if name_node is not None and (name_node.text or "").strip():
        return name_node.text.strip()
    return fallback


def _extract_method_sections(source_code_node: Optional[etree._Element], skip_method_names: Optional[Set[str]] = None) -> str:
    if source_code_node is None:
        return "_No source code found._\n"

    skip = skip_method_names or set()
    methods_found = False
    markdown_output = ""

    for method in source_code_node.iter():
        if _get_local_name(method) != "Method":
            continue

        name_node = _find_direct_child(method, "Name")
        source_node = _find_direct_child(method, "Source")

        if name_node is None or source_node is None:
            continue

        method_name = (name_node.text or "Unknown").strip() or "Unknown"
        if method_name in skip:
            continue

        methods_found = True
        method_source = (source_node.text or "").strip()

        markdown_output += f"### {method_name}\n"
        markdown_output += "```xpp\n"
        markdown_output += method_source + "\n"
        markdown_output += "```\n\n"

    if not methods_found:
        return "_No methods found._\n"

    return markdown_output


def detect_ax_type(xml_content: str) -> Optional[str]:
    try:
        root = etree.fromstring(xml_content.encode("utf-8"))
    except Exception:
        return None

    root_name = _get_local_name(root)
    if root_name in {"AxClass", "AxTable", "AxForm"}:
        return root_name
    return None


def parse_ax_class(xml_content: str) -> ParserResult:
    try:
        root = etree.fromstring(xml_content.encode("utf-8"))
        if _get_local_name(root) != "AxClass":
            return ParserResult(success=False, markdown="Error: XML root is not AxClass.")

        source_code_node = _find_direct_child(root, "SourceCode")
        declaration_node = _find_direct_child(source_code_node, "Declaration") if source_code_node is not None else None
        declaration_text = (declaration_node.text or "") if declaration_node is not None else ""

        if not declaration_text and source_code_node is None:
            return ParserResult(
                success=False,
                markdown="Error: Could not find Declaration or SourceCode.",
            )

        class_name = _extract_name(root, "Unknown Class")
        markdown_output = f"# {class_name}\n\n"
        markdown_output += "## Declaration\n"
        if declaration_text.strip():
            markdown_output += "```xpp\n"
            markdown_output += declaration_text.strip() + "\n"
            markdown_output += "```\n\n"
        else:
            markdown_output += "_No declaration found._\n\n"

        markdown_output += "## Methods\n"
        markdown_output += _extract_method_sections(source_code_node)

        return ParserResult(success=True, markdown=markdown_output)

    except Exception as e:
        return ParserResult(success=False, markdown=f"Error parsing XML: {str(e)}")


def parse_ax_table(xml_content: str) -> ParserResult:
    try:
        root = etree.fromstring(xml_content.encode("utf-8"))
        if _get_local_name(root) != "AxTable":
            return ParserResult(success=False, markdown="Error: XML root is not AxTable.")

        source_code_node = _find_direct_child(root, "SourceCode")
        declaration_node = _find_direct_child(source_code_node, "Declaration") if source_code_node is not None else None
        declaration_text = (declaration_node.text or "") if declaration_node is not None else ""

        table_name = _extract_name(root, "Unknown Table")
        markdown_output = f"# {table_name}\n\n"

        markdown_output += "## Declaration\n"
        if declaration_text.strip():
            markdown_output += "```xpp\n"
            markdown_output += declaration_text.strip() + "\n"
            markdown_output += "```\n\n"
        else:
            markdown_output += "_No declaration found._\n\n"

        markdown_output += "## Methods\n"
        markdown_output += _extract_method_sections(source_code_node)

        return ParserResult(success=True, markdown=markdown_output)
    except Exception as e:
        return ParserResult(success=False, markdown=f"Error parsing XML: {str(e)}")


def parse_ax_form(xml_content: str) -> ParserResult:
    try:
        root = etree.fromstring(xml_content.encode("utf-8"))
        if _get_local_name(root) != "AxForm":
            return ParserResult(success=False, markdown="Error: XML root is not AxForm.")

        source_code_node = _find_direct_child(root, "SourceCode")
        declaration_text = ""

        if source_code_node is not None:
            declaration_node = _find_direct_child(source_code_node, "Declaration")
            if declaration_node is not None and (declaration_node.text or "").strip():
                declaration_text = declaration_node.text
            else:
                class_declaration_method = None
                for method in source_code_node.iter():
                    if _get_local_name(method) != "Method":
                        continue
                    name_node = _find_direct_child(method, "Name")
                    if name_node is not None and (name_node.text or "").strip() == "classDeclaration":
                        class_declaration_method = method
                        break

                if class_declaration_method is not None:
                    source_node = _find_direct_child(class_declaration_method, "Source")
                    declaration_text = (source_node.text or "") if source_node is not None else ""

        form_name = _extract_name(root, "Unknown Form")
        markdown_output = f"# {form_name}\n\n"

        markdown_output += "## Declaration\n"
        if declaration_text.strip():
            markdown_output += "```xpp\n"
            markdown_output += declaration_text.strip() + "\n"
            markdown_output += "```\n\n"
        else:
            markdown_output += "_No declaration found._\n\n"

        markdown_output += "## Methods\n"
        markdown_output += _extract_method_sections(source_code_node, skip_method_names={"classDeclaration"})

        return ParserResult(success=True, markdown=markdown_output)
    except Exception as e:
        return ParserResult(success=False, markdown=f"Error parsing XML: {str(e)}")


def parse_ax_object(xml_content: str) -> ParserResult:
    object_type = detect_ax_type(xml_content)

    if object_type == "AxClass":
        return parse_ax_class(xml_content)
    if object_type == "AxTable":
        return parse_ax_table(xml_content)
    if object_type == "AxForm":
        return parse_ax_form(xml_content)

    return ParserResult(success=False, markdown="Error: Unsupported XML root type.")
