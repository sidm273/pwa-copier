################
# Created by: Crush:kimi-k3.1-pro:high
# Changed by: ChatGPT
# HUMAN VERIFICATION: lgtm
################
# /// script
# requires-python = ">=3.12"
# dependencies = [
#     "marimo==0.26.1",
#     "pillow==13.0.0",
#     "wigglystuff==0.6.3",
# ]
# [tool.marimo.display]
# theme = "dark"
# ///

import marimo

__generated_with = "0.26.1"
app = marimo.App(
    width="medium",
    app_title="Marimo UI Elements Test",
    css_file="../public/css/marimo.css",
    # html_head_file="head.html",
)


@app.cell
def _():
    import marimo as mo

    return (mo,)


@app.cell
def _(mo):
    mo.md("""
    # marimo + wigglystuff UI testpage.

    This notebook recreates the patterns from the
    [HTML5 Test Page](http://github.com/cbracco/html5-test-page)
    with native marimo 0.26.1 components, Markdown, and selected
    wigglystuff widgets.

    **This is clanker generated code.**

    Prompt used: using marimo pair and referring https://github.com/cbracco/html5-test-page
    and marimo skills as needed create a single marimo notebook which creates all
    these patterns in html but using marimo. if no pattern exists in
    marimo natively, mention that it is skipped.

    - Created by: Crush:kimi-k3.1-pro:high
    - Changed by: ChatGPT
    - HUMAN VERIFICATION: lgtm

    ## References
    - <https://github.com/cbracco/html5-test-page>
    - Media example URLs: marimo 0.26.1 mo.audio and mo.video docstrings.

    **Skipped** identifies a pattern without a native marimo or suitable
    wigglystuff equivalent. Raw HTML is not used as a fallback for skipped
    patterns. Some components provide the same visual or interactive pattern
    with different HTML semantics.
    """)


@app.cell
def _(mo):
    mo.md("""
    ## Contents

    - [Text](#text)
      - Headings, paragraphs, lists, blockquotes, disclosure, address,
        horizontal rules, tables, code, inline elements, and comments
    - [Embedded content](#embedded-content)
      - Images, background images, audio, video, canvas, meter, progress,
        inline SVG, iframe, embed, and object
    - [Form elements](#form-elements)
      - Inputs, select menus, checkboxes, radio buttons, textareas,
        HTML5 inputs, and action buttons
    """)


@app.cell
def _(mo):
    mo.md("""
    # Text
    """)


@app.cell
def _(mo):
    mo.md("""
    ## Headings

    # Heading 1
    ## Heading 2
    ### Heading 3
    #### Heading 4
    ##### Heading 5
    ###### Heading 6
    """)


@app.cell
def _(mo):
    mo.md("""
    ## Paragraphs

    A paragraph (from the Greek *paragraphos*, “to write beside” or
    “written beside”) is a self-contained unit of a discourse in writing
    dealing with a particular point or idea. A paragraph consists of one
    or more sentences. Though not required by the syntax of any language,
    paragraphs are usually an expected part of formal writing, used to
    organize longer prose.
    """)


@app.cell
def _(mo):
    mo.vstack(
        [
            mo.md("## Lists"),
            mo.callout(
                "Skipped: definition lists (`dl`, `dt`, and `dd`) have no "
                "native marimo Markdown or display component.",
                kind="warn",
            ),
            mo.md(
                """
                ### Ordered List

                1. List Item 1
                2. List Item 2
                   1. List Item 1
                   2. List Item 2
                      1. List Item 1
                      2. List Item 2
                         1. List Item 1
                         2. List Item 2
                         3. List Item 3
                      3. List Item 3
                   3. List Item 3
                3. List Item 3
                """
            ),
            mo.callout(
                "Skipped: alphabetic and Roman ordered-list marker types. "
                "Native Markdown uses numeric ordered-list markers.",
                kind="warn",
            ),
            mo.md(
                """
                ### Unordered List

                - List Item 1
                - List Item 2
                  - List Item 1
                  - List Item 2
                    - List Item 1
                    - List Item 2
                      - List Item 1
                      - List Item 2
                        - List Item 1
                        - List Item 2
                        - List Item 3
                    - List Item 3
                  - List Item 3
                - List Item 3
                """
            ),
        ],
        align="start",
    )


@app.cell
def _(mo):
    mo.md("""
    ## Blockquotes

    > A block quotation (also known as a long quotation or extract) is a
    > quotation in a written document that is set off from the main text
    > as a paragraph, or block of text.
    >
    > It is typically distinguished visually using indentation and a
    > different typeface or smaller size quotation. It may or may not
    > include a citation, usually placed at the bottom.
    >
    > — *[Said no one, ever.](#! )*
    """)


@app.cell
def _(mo):
    mo.vstack(
        [
            mo.md("## Details / Summary"),
            mo.accordion(
                {
                    "Expand for details": (
                        "Lorem ipsum dolor sit amet consectetur adipisicing "
                        "elit. Cum, odio! Odio natus ullam ad quaerat, eaque "
                        "necessitatibus, aliquid distinctio similique "
                        "voluptatibus dicta consequuntur animi. Quaerat "
                        "facilis quidem unde eos! Ipsa."
                    )
                }
            ),
        ],
        align="start",
    )


@app.cell
def _(mo):
    mo.vstack(
        [
            mo.md("## Address"),
            mo.callout(
                "Skipped: the semantic `address` element has no native "
                "marimo equivalent.",
                kind="warn",
            ),
        ],
        align="start",
    )


@app.cell
def _(mo):
    mo.md("""
    ## Horizontal rules

    Above the rule.

    ---

    Below the rule.
    """)


@app.cell
def _(mo):
    table_data = [
        {
            f"Table Heading {column}": f"Table Cell {column}"
            for column in range(1, 6)
        }
        for _row in range(4)
    ]
    mo.vstack(
        [
            mo.md("## Tabular data"),
            mo.ui.table(
                table_data,
                label="Table Caption",
                pagination=False,
                selection=None,
                show_search=False,
                show_data_types=False,
            ),
            mo.callout(
                "Skipped: the semantic table footer (`tfoot`). The native "
                "table label represents the caption.",
                kind="warn",
            ),
        ],
        align="start",
    )


@app.cell
def _(mo):
    mo.vstack(
        [
            mo.md("## Code"),
            mo.md("**Inline code:** `<div>code</div>`"),
            mo.callout(
                "Skipped: semantic keyboard input (`kbd`) and sample output "
                "(`samp`) elements.",
                kind="warn",
            ),
            mo.md("### Pre-formatted text"),
            mo.plain_text(
                "P R E F O R M A T T E D T E X T\n"
                "! \" # $ % & ' ( ) * + , - . /\n"
                "0 1 2 3 4 5 6 7 8 9 : ; < = > ?\n"
                "@ A B C D E F G H I J K L M N O\n"
                "P Q R S T U V W X Y Z [ \\ ] ^ _\n"
                "` a b c d e f g h i j k l m n o\n"
                "p q r s t u v w x y z { | } ~"
            ),
        ],
        align="start",
    )


@app.cell
def _(mo):
    mo.vstack(
        [
            mo.md("## Inline elements"),
            mo.md(
                """
                [This is a text link](#!).

                **Strong is used to indicate strong importance.**

                *This text has added emphasis.*

                The **b element** uses native strong formatting as its visual
                equivalent.

                The *i element* uses native emphasis as its visual equivalent.

                ~~This text is deleted~~ and ~~this text has a strikethrough~~.
                """
            ),
            mo.callout(
                "Skipped: semantic `u`, `ins`, `del`, `sup`, `sub`, `small`, "
                "`abbr`, `q`, `cite`, `dfn`, `mark`, `var`, and `time` "
                "elements. Native marimo Markdown has no dedicated equivalents.",
                kind="warn",
            ),
        ],
        align="start",
    )


@app.cell
def _(mo):
    mo.vstack(
        [
            mo.md("## HTML Comments"),
            mo.callout(
                "Skipped: marimo display output has no native HTML-comment "
                "component. Python comments do not create HTML comments.",
                kind="warn",
            ),
        ],
        align="start",
    )


@app.cell
def _(mo):
    mo.md("""
    # Embedded content
    """)


@app.cell
def _(mo):
    mo.vstack(
        [
            mo.md("## Images"),
            mo.md("### Plain image"),
            mo.image(src="https://picsum.photos/480/480", alt="Photo"),
            mo.md("### Figure with an image"),
            mo.image(src="https://picsum.photos/420/420", alt="Photo"),
            mo.md("### Figure with an image and caption"),
            mo.image(
                src="https://picsum.photos/420/420",
                alt="Photo",
                caption="Here is a caption for this image.",
            ),
            mo.callout(
                "Skipped: responsive `picture` and `source` elements. "
                "`mo.image` accepts one image source.",
                kind="warn",
            ),
        ],
        align="start",
    )


@app.cell
def _(mo):
    mo.vstack(
        [
            mo.md("## Background images"),
            mo.callout(
                "Skipped: CSS background images have no native marimo display "
                "component.",
                kind="warn",
            ),
        ],
        align="start",
    )


@app.cell
def _(mo):
    mo.vstack(
        [
            mo.md("## Audio"),
            mo.audio(
                src="https://upload.wikimedia.org/wikipedia/commons/8/8c/"
                "Ivan_Ili%C4%87-Chopin_-_Prelude_no._1_in_C_major.ogg"
            ),
        ],
        align="start",
    )


@app.cell
def _(mo):
    mo.vstack(
        [
            mo.md("## Video"),
            mo.video(
                src="https://docs.marimo.io/_static/readme-ui.mp4",
                width="100%",
            ),
        ],
        align="start",
    )


@app.cell
def _(mo):
    from wigglystuff import Paint

    # Source: https://koaning.github.io/wigglystuff/reference/paint/
    mo.vstack(
        [
            mo.md("## Canvas"),
            mo.md("Interactive canvas supplied by wigglystuff `Paint`."),
            mo.ui.anywidget(Paint(width=280, height=210)),
            mo.md("## Meter"),
            mo.callout(
                "Skipped: the semantic `meter` element has no native marimo "
                "or suitable wigglystuff equivalent.",
                kind="warn",
            ),
        ],
        align="start",
    )


@app.cell
def _(mo):
    with mo.status.progress_bar(
        total=10,
        title="Progress",
        subtitle="2 out of 10",
        show_rate=False,
        show_eta=False,
    ) as progress:
        progress.update(increment=2)
    mo.vstack([mo.md("## Progress"), progress], align="start")


@app.cell
def _(mo):
    import base64

    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" '
        'viewBox="0 0 100 100"><circle cx="50" cy="50" r="50" '
        'fill="#1fa3ec" /></svg>'
    )
    svg_uri = (
        "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()
    )
    mo.vstack(
        [
            mo.md("## Inline SVG"),
            mo.image(src=svg_uri, alt="Blue circle", width=100, height=100),
        ],
        align="start",
    )


@app.cell
def _(mo):
    mo.vstack(
        [
            mo.md("## IFrame"),
            mo.iframe(
                "<h1>Embedded HTML</h1><p>This is a native marimo iframe.</p>",
                height="150px",
            ),
        ],
        align="start",
    )


@app.cell
def _(mo):
    mo.vstack(
        [
            mo.md("## Embed"),
            mo.callout(
                "Skipped: the HTML `embed` element has no native marimo "
                "equivalent.",
                kind="warn",
            ),
            mo.md("## Object"),
            mo.callout(
                "Skipped: the HTML `object` element has no native marimo "
                "equivalent.",
                kind="warn",
            ),
        ],
        align="start",
    )


@app.cell
def _(mo):
    mo.vstack(
        [
            mo.md("# Form elements"),
            mo.callout(
                "Skipped: `fieldset` and `legend` grouping semantics. Native "
                "headings, labels, layout, and forms provide the remaining "
                "patterns.",
                kind="warn",
            ),
        ],
        align="start",
    )


@app.cell
def _(mo):
    mo.vstack(
        [
            mo.md("## Input fields"),
            mo.ui.text(
                label="Text Input",
                placeholder="Text Input",
                full_width=True,
            ),
            mo.ui.text(
                label="Password",
                placeholder="Type your Password",
                kind="password",
                full_width=True,
            ),
            mo.ui.text(
                label="Web Address",
                placeholder="https://yoursite.com",
                kind="url",
                full_width=True,
            ),
            mo.ui.text(
                label="Email Address",
                placeholder="name@email.com",
                kind="email",
                full_width=True,
            ),
            mo.callout(
                "Skipped: telephone (`tel`) and search (`search`) input types "
                "have no native marimo `mo.ui.text` kind.",
                kind="warn",
            ),
            mo.ui.number(label="Number Input", full_width=True),
            mo.ui.file(label="File Input"),
        ],
        align="start",
    )


@app.cell
def _(mo):
    options = ["Option One", "Option Two", "Option Three"]
    mo.vstack(
        [
            mo.md("## Select menus"),
            mo.ui.dropdown(
                options=options,
                value="Option One",
                label="Select",
                full_width=True,
            ),
            mo.ui.multiselect(
                options=options,
                value=["Option One"],
                label="Select (multiple)",
                full_width=True,
            ),
            mo.callout(
                "Skipped: option groups (`optgroup`) have no native marimo "
                "dropdown or multiselect equivalent.",
                kind="warn",
            ),
        ],
        align="start",
    )


@app.cell
def _(mo):
    mo.vstack(
        [
            mo.md("## Checkboxes"),
            mo.ui.checkbox(value=True, label="Choice A"),
            mo.ui.checkbox(label="Choice B"),
            mo.ui.checkbox(label="Choice C"),
            mo.md("## Radio buttons"),
            mo.ui.radio(
                options=["Option 1", "Option 2", "Option 3"],
                value="Option 1",
                label="Choose one option",
            ),
            mo.md("## Textareas"),
            mo.ui.text_area(
                label="Textarea",
                placeholder="Enter your message here",
                rows=8,
                full_width=True,
            ),
        ],
        align="start",
    )


@app.cell
def _(mo):
    from wigglystuff import ColorPicker

    # Source: https://koaning.github.io/wigglystuff/reference/color-picker/
    mo.vstack(
        [
            mo.md("## HTML5 inputs"),
            mo.md("**Color input** — wigglystuff `ColorPicker`"),
            mo.ui.anywidget(ColorPicker(color="#000000")),
            mo.callout(
                "Skipped: month, week, time-only, and datalist inputs have "
                "no native marimo or suitable wigglystuff equivalents.",
                kind="warn",
            ),
            mo.ui.number(
                start=0,
                stop=10,
                step=1,
                value=5,
                label="Number input",
                full_width=True,
            ),
            mo.ui.slider(
                start=0,
                stop=100,
                value=10,
                label="Range input",
                show_value=True,
                full_width=True,
            ),
            mo.ui.date(
                value="1970-01-01",
                label="Date input",
                full_width=True,
            ),
            mo.ui.datetime(
                value="1970-01-01T00:00",
                label="Datetime-local input",
                full_width=True,
            ),
        ],
        align="start",
    )


@app.cell
def _(mo):
    mo.vstack(
        [
            mo.md("## Action buttons"),
            mo.hstack(
                [
                    mo.ui.button(label="Button"),
                    mo.ui.button(label="Disabled button", disabled=True),
                ],
                justify="start",
            ),
            mo.ui.text(label="Submit or reset this form").form(
                submit_button_label="Submit",
                show_clear_button=True,
                clear_button_label="Reset",
            ),
            mo.ui.text(label="Disabled submit form").form(
                submit_button_label="Disabled submit",
                submit_button_disabled=True,
            ),
            mo.callout(
                "Native marimo uses the same button component for HTML "
                "`input type=button` and `button`. Submit and reset are form "
                "actions, so their duplicate HTML markup variants are "
                "represented once.",
                kind="info",
            ),
        ],
        align="start",
    )


@app.cell
def _(mo):
    mo.md("""
    ---

    References: [HTML5 Test Page](http://github.com/cbracco/html5-test-page)
    and [wigglystuff](https://koaning.github.io/wigglystuff/).
    Unsupported patterns are marked **Skipped** above.
    """)


if __name__ == "__main__":
    app.run()
