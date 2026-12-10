"""
Chromedp Simulation Helper

Simulates Chrome DevTools Protocol (CDP) action pipelines, page context,
selector strategies, waits, fluent assertions, and Go chromedp code generation.
"""

import dataclasses
from enum import Enum
from typing import Any, Callable, Dict, List, Optional, Union


class By(Enum):
    QUERY = "by_query"
    ID = "by_id"
    JS_PATH = "by_jspath"
    SEARCH = "by_search"


@dataclasses.dataclass
class Element:
    tag: str
    id: str = ""
    classes: List[str] = dataclasses.field(default_factory=list)
    attributes: Dict[str, str] = dataclasses.field(default_factory=dict)
    text: str = ""
    value: str = ""
    visible: bool = True
    enabled: bool = True


class Page:
    def __init__(self, url: str = "about:blank", title: str = ""):
        self.url = url
        self.title = title
        self.elements: Dict[str, Element] = {}
        self.js_context: Dict[str, Any] = {}

    def add_element(self, element: Element) -> None:
        key = element.id if element.id else f"{element.tag}_{len(self.elements)}"
        self.elements[key] = element

    def find_element(self, query: str, by: By = By.QUERY) -> Optional[Element]:
        if by == By.ID:
            clean_query = query.lstrip("#")
            for el in self.elements.values():
                if el.id == clean_query:
                    return el
            return None

        if by == By.QUERY:
            clean_query = query.strip()
            if clean_query.startswith("#"):
                target_id = clean_query[1:]
                for el in self.elements.values():
                    if el.id == target_id:
                        return el
            elif clean_query.startswith("."):
                target_class = clean_query[1:]
                for el in self.elements.values():
                    if target_class in el.classes:
                        return el
            else:
                for el in self.elements.values():
                    if el.tag == clean_query:
                        return el

        if by == By.JS_PATH:
            for el in self.elements.values():
                if el.id in query or el.tag in query:
                    return el

        for el in self.elements.values():
            if query in (el.id, el.tag, el.text):
                return el
        return None


class CDPLog:
    def __init__(self, method: str, params: Dict[str, Any]):
        self.method = method
        self.params = params


class Context:
    def __init__(self, page: Optional[Page] = None):
        self.page = page or Page()
        self.logs: List[CDPLog] = []

    def log(self, method: str, **params: Any) -> None:
        self.logs.append(CDPLog(method=method, params=params))

    def run(self, *actions: Union[Callable[["Context"], None], "ActionGroup"]) -> "Context":
        for act in actions:
            if callable(act):
                act(self)
            elif isinstance(act, ActionGroup):
                act.run(self)
        return self


class ActionGroup:
    def __init__(self, actions: List[Callable[[Context], None]]):
        self.actions = actions

    def run(self, ctx: Context) -> None:
        for act in self.actions:
            act(ctx)


class ValueRef:
    """Container to capture values from actions like value, text, title, location."""

    def __init__(self, value: Any = None):
        self.value = value

    def set(self, val: Any) -> None:
        self.value = val

    def get(self) -> Any:
        return self.value

    def __repr__(self) -> str:
        return f"ValueRef({self.value!r})"


# Action Factories (chromedp style)

def navigate(url: str) -> Callable[[Context], None]:
    def _action(ctx: Context) -> None:
        ctx.log("Page.navigate", url=url)
        ctx.page.url = url
    _action.__name__ = f"navigate('{url}')"
    return _action


def click(selector: str, by: By = By.QUERY) -> Callable[[Context], None]:
    def _action(ctx: Context) -> None:
        ctx.log("DOM.querySelector", selector=selector, by=by.value)
        el = ctx.page.find_element(selector, by=by)
        if not el:
            raise RuntimeError(f"Element not found for click: {selector}")
        if not el.visible:
            raise RuntimeError(f"Element not visible for click: {selector}")
        if not el.enabled:
            raise RuntimeError(f"Element disabled for click: {selector}")
        ctx.log("Input.dispatchMouseEvent", type="click", selector=selector)

        if "onclick_navigate" in el.attributes:
            ctx.page.url = el.attributes["onclick_navigate"]
        if "onclick_value" in el.attributes and "target_id" in el.attributes:
            target = ctx.page.find_element(el.attributes["target_id"], by=By.ID)
            if target:
                target.value = el.attributes["onclick_value"]
    _action.__name__ = f"click('{selector}')"
    return _action


def send_keys(selector: str, text: str, by: By = By.QUERY) -> Callable[[Context], None]:
    def _action(ctx: Context) -> None:
        ctx.log("DOM.querySelector", selector=selector, by=by.value)
        el = ctx.page.find_element(selector, by=by)
        if not el:
            raise RuntimeError(f"Element not found for send_keys: {selector}")
        if not el.visible:
            raise RuntimeError(f"Element not visible for send_keys: {selector}")
        ctx.log("Input.insertText", text=text, selector=selector)
        el.value += text
    _action.__name__ = f"send_keys('{selector}', '{text}')"
    return _action


def set_value(selector: str, val: str, by: By = By.QUERY) -> Callable[[Context], None]:
    def _action(ctx: Context) -> None:
        ctx.log("DOM.setAttributeValue", selector=selector, value=val)
        el = ctx.page.find_element(selector, by=by)
        if not el:
            raise RuntimeError(f"Element not found for set_value: {selector}")
        el.value = val
    _action.__name__ = f"set_value('{selector}', '{val}')"
    return _action


def value(selector: str, ref: ValueRef, by: By = By.QUERY) -> Callable[[Context], None]:
    def _action(ctx: Context) -> None:
        ctx.log("DOM.getValue", selector=selector)
        el = ctx.page.find_element(selector, by=by)
        if not el:
            raise RuntimeError(f"Element not found for value: {selector}")
        ref.set(el.value)
    _action.__name__ = f"value('{selector}')"
    return _action


def text(selector: str, ref: ValueRef, by: By = By.QUERY) -> Callable[[Context], None]:
    def _action(ctx: Context) -> None:
        ctx.log("DOM.getText", selector=selector)
        el = ctx.page.find_element(selector, by=by)
        if not el:
            raise RuntimeError(f"Element not found for text: {selector}")
        ref.set(el.text)
    _action.__name__ = f"text('{selector}')"
    return _action


def title(ref: ValueRef) -> Callable[[Context], None]:
    def _action(ctx: Context) -> None:
        ctx.log("Target.getTargetInfo")
        ref.set(ctx.page.title)
    _action.__name__ = "title"
    return _action


def location(ref: ValueRef) -> Callable[[Context], None]:
    def _action(ctx: Context) -> None:
        ctx.log("Page.getNavigationHistory")
        ref.set(ctx.page.url)
    _action.__name__ = "location"
    return _action


def wait_visible(selector: str, by: By = By.QUERY, max_retries: int = 3) -> Callable[[Context], None]:
    def _action(ctx: Context) -> None:
        ctx.log("DOM.waitVisible", selector=selector)
        for _ in range(max_retries):
            el = ctx.page.find_element(selector, by=by)
            if el and el.visible:
                return
        raise TimeoutError(f"WaitVisible timed out for selector: {selector}")
    _action.__name__ = f"wait_visible('{selector}')"
    return _action


def wait_not_present(selector: str, by: By = By.QUERY, max_retries: int = 3) -> Callable[[Context], None]:
    def _action(ctx: Context) -> None:
        ctx.log("DOM.waitNotPresent", selector=selector)
        for _ in range(max_retries):
            el = ctx.page.find_element(selector, by=by)
            if not el:
                return
        raise TimeoutError(f"WaitNotPresent timed out for selector: {selector}")
    _action.__name__ = f"wait_not_present('{selector}')"
    return _action


def evaluate(expression: str, ref: Optional[ValueRef] = None) -> Callable[[Context], None]:
    def _action(ctx: Context) -> None:
        ctx.log("Runtime.evaluate", expression=expression)
        res = ctx.page.js_context.get(expression, f"result_of({expression})")
        if ref:
            ref.set(res)
    _action.__name__ = f"evaluate('{expression}')"
    return _action


def screenshot(ref: ValueRef, format_: str = "png") -> Callable[[Context], None]:
    def _action(ctx: Context) -> None:
        ctx.log("Page.captureScreenshot", format=format_)
        ref.set(f"data:image/{format_};base64,mock_screenshot_data")
    _action.__name__ = "screenshot"
    return _action


# Code Generator

class CodeGenerator:
    """Generates Go chromedp source code from action metadata dicts."""

    @staticmethod
    def to_go_chromedp(actions_meta: List[Dict[str, Any]]) -> str:
        lines = [
            "package main",
            "",
            "import (",
            '\t"context"',
            '\t"log"',
            '\t"time"',
            '\t"github.com/chromedp/chromedp"',
            ")",
            "",
            "func main() {",
            "\tctx, cancel := chromedp.NewContext(context.Background())",
            "\tdefer cancel()",
            "",
            "\tctx, cancel = context.WithTimeout(ctx, 15*time.Second)",
            "\tdefer cancel()",
            "",
            "\tvar title, val string",
            "\terr := chromedp.Run(ctx,",
        ]

        for item in actions_meta:
            act_type = item.get("type")
            if act_type == "navigate":
                lines.append(f'\t\tchromedp.Navigate(`{item["url"]}`),')
            elif act_type == "click":
                by_str = CodeGenerator._go_by(item.get("by", By.QUERY))
                lines.append(f'\t\tchromedp.Click(`{item["selector"]}`, {by_str}),')
            elif act_type == "send_keys":
                by_str = CodeGenerator._go_by(item.get("by", By.QUERY))
                lines.append(f'\t\tchromedp.SendKeys(`{item["selector"]}`, `{item["text"]}`, {by_str}),')
            elif act_type == "wait_visible":
                by_str = CodeGenerator._go_by(item.get("by", By.QUERY))
                lines.append(f'\t\tchromedp.WaitVisible(`{item["selector"]}`, {by_str}),')
            elif act_type == "value":
                by_str = CodeGenerator._go_by(item.get("by", By.QUERY))
                lines.append(f'\t\tchromedp.Value(`{item["selector"]}`, &val, {by_str}),')
            elif act_type == "title":
                lines.append('\t\tchromedp.Title(&title),')

        lines.extend([
            "\t)",
            "\tif err != nil {",
            "\t\tlog.Fatal(err)",
            "\t}",
            "}",
        ])
        return "\n".join(lines)

    @staticmethod
    def _go_by(by_val: Union[By, str]) -> str:
        if isinstance(by_val, By):
            by_val = by_val.value
        if "id" in str(by_val).lower():
            return "chromedp.ByID"
        if "jspath" in str(by_val).lower():
            return "chromedp.ByJSPath"
        if "search" in str(by_val).lower():
            return "chromedp.BySearch"
        return "chromedp.ByQuery"


# Fluent Assertion Helper

class ChromedpAssert:
    def __init__(self, ctx: Context):
        self.ctx = ctx

    def title_equals(self, expected: str) -> "ChromedpAssert":
        assert self.ctx.page.title == expected, f"Expected title '{expected}', got '{self.ctx.page.title}'"
        return self

    def url_equals(self, expected: str) -> "ChromedpAssert":
        assert self.ctx.page.url == expected, f"Expected URL '{expected}', got '{self.ctx.page.url}'"
        return self

    def element_text_equals(self, selector: str, expected: str, by: By = By.QUERY) -> "ChromedpAssert":
        el = self.ctx.page.find_element(selector, by=by)
        assert el is not None, f"Element '{selector}' not found"
        assert el.text == expected, f"Expected element text '{expected}', got '{el.text}'"
        return self

    def element_value_equals(self, selector: str, expected: str, by: By = By.QUERY) -> "ChromedpAssert":
        el = self.ctx.page.find_element(selector, by=by)
        assert el is not None, f"Element '{selector}' not found"
        assert el.value == expected, f"Expected element value '{expected}', got '{el.value}'"
        return self

    def element_is_visible(self, selector: str, by: By = By.QUERY) -> "ChromedpAssert":
        el = self.ctx.page.find_element(selector, by=by)
        assert el is not None and el.visible, f"Element '{selector}' is not visible"
        return self

    def log_contains_method(self, method: str) -> "ChromedpAssert":
        methods = [log.method for log in self.ctx.logs]
        assert method in methods, f"CDP method '{method}' not found in logs: {methods}"
        return self
