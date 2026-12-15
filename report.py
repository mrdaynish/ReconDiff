"""Terminal summary and portable, escaped HTML report."""
from html import escape
from pathlib import Path


def publish(title, subtitle, headers, rows, output, inputs):
    print(title, " / ", subtitle)
    print(" | ".join(headers))
    for row in rows:
        print(" | ".join(row))
    print(f"{len(rows)} rows")
    if not output:
        return
    if output.suffix.lower() != ".html" or any(
        output.resolve() == path.resolve() or (output.exists() and output.samefile(path))
        for path in inputs
    ):
        raise ValueError("Choose a separate .html report file")
    head = "".join(f"<th>{escape(key)}</th>" for key in headers)
    body = []
    for row in rows:
        cells = "".join(f"<td>{escape(value)}</td>" for value in row)
        body.append(f"<tr>{cells}</tr>")
    output.write_text(f"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>{title} | Assessment</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#0b1423;color:#edf5ff;font:16px system-ui}}
main{{max-width:1190px;margin:auto;padding:42px 28px}}header{{border-top:4px solid #58e1cc;padding-top:22px}}
small,td:nth-child(5){{color:#58e1cc;font-weight:650}}
small{{letter-spacing:2px}}h1{{font-size:38px;margin:8px 0}}p{{color:#b2c4db;margin:0 0 25px}}
section{{overflow:auto;border:1px solid #2a405a;border-radius:12px}}
table{{border-collapse:collapse;width:100%;text-align:left;background:#101e31}}
th{{background:#1c3048;color:#c6d8ef;font-size:13px}}td,th{{padding:15px 14px;border-bottom:1px solid #26374c}}
td{{font:14px ui-monospace,monospace;white-space:nowrap}}tr:hover{{background:#1b3148}}
footer{{font-size:14px;margin-top:20px;color:#a5b8d1}}
</style><main><header><small>NETWORK RETEST &nbsp; / &nbsp; {len(rows)} ROWS</small>
<h1>{title}</h1><p>{escape(subtitle)}</p></header>
<section><table><thead><tr>{head}</tr></thead><tbody>{''.join(body)}</tbody></table></section>
<footer>Matches use exact IP addresses. Confirm host identity and vantage point before closing findings.</footer></main></html>""", encoding="utf-8")
