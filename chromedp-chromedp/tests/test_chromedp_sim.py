import sys
import pytest

sys.path.insert(0, 'scripts')

from chromedp_sim import (
    By,
    Element,
    Page,
    Context,
    ValueRef,
    navigate,
    click,
    send_keys,
    set_value,
    value,
    text,
    title,
    location,
    wait_visible,
    wait_not_present,
    evaluate,
    screenshot,
    CodeGenerator,
    ChromedpAssert,
)


def test_page_element_search():
    page = Page(url="https://example.com", title="Example Domain")
    elem1 = Element(tag="input", id="search-input", value="initial", classes=["form-control"])
    elem2 = Element(tag="button", id="btn-submit", text="Submit", classes=["btn", "btn-primary"])
    page.add_element(elem1)
    page.add_element(elem2)

    by_id_res = page.find_element("search-input", by=By.ID)
    assert by_id_res is not None
    assert by_id_res.value == "initial"

    by_query_id = page.find_element("#btn-submit", by=By.QUERY)
    assert by_query_id is not None
    assert by_query_id.text == "Submit"

    by_query_class = page.find_element(".btn", by=By.QUERY)
    assert by_query_class is not None
    assert by_query_class.id == "btn-submit"

    by_tag = page.find_element("input", by=By.QUERY)
    assert by_tag is not None
    assert by_tag.id == "search-input"


def test_context_run_and_actions():
    page = Page(url="about:blank", title="Login Page")
    user_input = Element(tag="input", id="username", value="", visible=True)
    pass_input = Element(tag="input", id="password", value="", visible=True)
    login_btn = Element(
        tag="button",
        id="login-btn",
        text="Log In",
        attributes={"onclick_navigate": "https://example.com/dashboard"}
    )
    page.add_element(user_input)
    page.add_element(pass_input)
    page.add_element(login_btn)

    ctx = Context(page=page)

    val_title = ValueRef()
    val_loc = ValueRef()
    val_user = ValueRef()

    ctx.run(
        navigate("https://example.com/login"),
        title(val_title),
        wait_visible("#username", by=By.QUERY),
        send_keys("#username", "alice", by=By.QUERY),
        set_value("#password", "secret123", by=By.QUERY),
        value("#username", val_user, by=By.QUERY),
        click("#login-btn", by=By.QUERY),
        location(val_loc),
    )

    assert page.url == "https://example.com/dashboard"
    assert user_input.value == "alice"
    assert pass_input.value == "secret123"
    assert val_user.get() == "alice"
    assert val_loc.get() == "https://example.com/dashboard"

    methods = [log.method for log in ctx.logs]
    assert "Page.navigate" in methods
    assert "Input.insertText" in methods
    assert "Input.dispatchMouseEvent" in methods


def test_wait_visible_and_not_present_timeout():
    page = Page()
    hidden_elem = Element(tag="div", id="spinner", visible=False)
    page.add_element(hidden_elem)

    ctx = Context(page=page)

    with pytest.raises(TimeoutError, match="WaitVisible timed out"):
        ctx.run(wait_visible("#spinner", max_retries=2))

    visible_elem = Element(tag="div", id="modal", visible=True)
    page.add_element(visible_elem)

    with pytest.raises(TimeoutError, match="WaitNotPresent timed out"):
        ctx.run(wait_not_present("#modal", max_retries=2))


def test_evaluate_and_screenshot():
    page = Page()
    page.js_context["1 + 1"] = 2
    ctx = Context(page=page)

    res_ref = ValueRef()
    shot_ref = ValueRef()

    ctx.run(
        evaluate("1 + 1", ref=res_ref),
        screenshot(ref=shot_ref, format_="png"),
    )

    assert res_ref.get() == 2
    assert "data:image/png;base64" in shot_ref.get()


def test_code_generator():
    actions = [
        {"type": "navigate", "url": "https://example.com"},
        {"type": "wait_visible", "selector": "#username", "by": By.ID},
        {"type": "send_keys", "selector": "#username", "text": "admin", "by": By.ID},
        {"type": "click", "selector": "#submit", "by": By.ID},
        {"type": "value", "selector": "#status", "by": By.QUERY},
        {"type": "title"},
    ]

    go_code = CodeGenerator.to_go_chromedp(actions)
    assert "package main" in go_code
    assert "chromedp.Navigate(`https://example.com`)" in go_code
    assert "chromedp.WaitVisible(`#username`, chromedp.ByID)" in go_code
    assert "chromedp.SendKeys(`#username`, `admin`, chromedp.ByID)" in go_code
    assert "chromedp.Click(`#submit`, chromedp.ByID)" in go_code
    assert "chromedp.Title(&title)" in go_code


def test_fluent_assertions():
    page = Page(url="https://example.com/app", title="App Title")
    header = Element(tag="h1", id="header", text="Welcome Page")
    status = Element(tag="span", id="status", value="Active")
    page.add_element(header)
    page.add_element(status)

    ctx = Context(page=page)
    ctx.run(navigate("https://example.com/app"))

    assertion = ChromedpAssert(ctx)
    assertion.title_equals("App Title") \
             .url_equals("https://example.com/app") \
             .element_text_equals("#header", "Welcome Page") \
             .element_value_equals("#status", "Active") \
             .log_contains_method("Page.navigate")
