from jinja2 import Environment, FileSystemLoader

env = Environment(loader=FileSystemLoader("templates"), autoescape=False)


def render_item_page(item) -> str:
    return env.get_template("item.html").render(item=item)
