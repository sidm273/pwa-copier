################
# Created by: Codex:GPT-6.1-Sol:medium
# Changed by: Crush:glm-5.3-flash:high
# HUMAN VERIFICATION: lgtm
################
# /// script
# requires-python = ">=3.14"
# dependencies = [
#     "marimo==0.26.1",
#     "segno==1.6.6",
# ]
# [tool.marimo.display]
# theme = "dark"
# ///

import marimo

__generated_with = "0.26.1"
app = marimo.App(
    width="medium",
    app_title="Segno QR Generator",
)


@app.cell
def _():
    from io import BytesIO

    import marimo as mo
    import segno

    return BytesIO, mo, segno


@app.cell
def _(mo):
    text = mo.ui.text(
        label="Text or URL",
        value="https://example.com",
        full_width=True,
    )
    text
    return (text,)


@app.cell
def _(BytesIO, mo, segno, text):
    value = text.value.strip()
    if value:
        qr = segno.make(value, error="m")
        svg = BytesIO()
        png = BytesIO()
        qr.save(svg, kind="svg", scale=8, light="#fff")
        qr.save(png, kind="png", scale=8, light="#fff")
        result = mo.vstack(
            [
                mo.image(
                    src=qr.svg_data_uri(scale=8, dark="#ECEEED"),
                    alt="Generated QR code",
                    width=256,
                ),
                mo.hstack(
                    [
                        mo.download(
                            data=svg.getvalue(),
                            filename="qrcode.svg",
                            mimetype="image/svg+xml",
                            label="Download SVG",
                        ),
                        mo.download(
                            data=png.getvalue(),
                            filename="qrcode.png",
                            mimetype="image/png",
                            label="Download PNG",
                        ),
                    ],
                    justify="start",
                ),
            ],
            align="center",
        )
    else:
        result = mo.md("Enter text or a URL to create a QR code.")
    result


if __name__ == "__main__":
    app.run()
