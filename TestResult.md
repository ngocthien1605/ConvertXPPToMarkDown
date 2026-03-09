# Test Result - XML Patterns (Post-Fix)

## Scope
- Input folder: `C:\Thien\ConvertXPPToMarkDown\xml_pattern`
- Files tested:
  - `AxClass_Tax.xml` (Class pattern)
  - `AxTable_SalesLine.xml` (Table pattern)
  - `AxForm_SalesTable.xml` (Form pattern)
- Parser path tested: `backend/main.py` upload flow uses `parse_ax_object(...)`

## Unit Test Command
```powershell
python -m unittest discover -s backend/tests -v
```

## Unit Test Output
```text
Ran 5 tests in 0.346s
OK
```

## Functional Verification Command
```powershell
python -c "from pathlib import Path; import sys; sys.path.insert(0,'backend'); from parser import parse_ax_object; files=['xml_pattern/AxClass_Tax.xml','xml_pattern/AxTable_SalesLine.xml','xml_pattern/AxForm_SalesTable.xml'];
for f in files:
    content=Path(f).read_text(encoding='utf-8')
    r=parse_ax_object(content)
    md=r.markdown
    title=md.splitlines()[0] if md else ''
    methods=md.count('\n### ')
    print(f'{f}|success={r.success}|title={title}|methods={methods}|md_chars={len(md)}')"
```

## Functional Verification Output
```text
xml_pattern/AxClass_Tax.xml|success=True|title=# Tax|methods=510|md_chars=1425315
xml_pattern/AxTable_SalesLine.xml|success=True|title=# SalesLine|methods=805|md_chars=863859
xml_pattern/AxForm_SalesTable.xml|success=True|title=# SalesTable|methods=680|md_chars=524628
```

## Results Summary

| Pattern | File | Success | Markdown Title | Method Sections | Notes |
|---|---|---|---|---:|---|
| Class | `AxClass_Tax.xml` | Yes | `# Tax` | 510 | Uses root `<Name>` correctly. |
| Table | `AxTable_SalesLine.xml` | Yes | `# SalesLine` | 805 | Parsed by dedicated `AxTable` parser. |
| Form | `AxForm_SalesTable.xml` | Yes | `# SalesTable` | 680 | Parsed by dedicated `AxForm` parser; `classDeclaration` excluded from method list. |

## Conclusion
- All unit tests pass.
- Class/Table/Form all parse successfully.
- Titles now come from root `<Name>` tag, not file name.
