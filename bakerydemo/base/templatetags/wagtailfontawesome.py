from django import template
from django.templatetags.static import static
from django.utils.html import format_html

register = template.Library()


@register.simple_tag
def fontawesome_css():
    """Font Awesome 4.7 CSS 링크.

    wagtailfontawesome 패키지(1.2.1, 2020)는 Wagtail 8.1과 맞지 않아(wagtail.core.hooks 임포트)
    뺐다. 템플릿의 {% load wagtailfontawesome %} · {% fontawesome_css %}는 그대로 둔다.
    CSS와 글꼴은 패키지 판(4.7.0)을 static/wagtailfontawesome/ 으로 옮겨 왔다.
    """
    return format_html(
        '<link rel="stylesheet" href="{}">', static("wagtailfontawesome/css/fontawesome.css")
    )
