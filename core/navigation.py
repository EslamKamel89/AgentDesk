from typing import NotRequired, TypedDict

from django.contrib import admin
from django.http import HttpRequest
from django.urls import reverse


class SidebarItem(TypedDict):
    title: str
    icon: str
    link: str


class SidebarGroup(TypedDict):
    title: NotRequired[str]
    separator: NotRequired[bool]
    items: list[SidebarItem]


SECTIONS = {
    "Operations": (
        ("orders.order", "Orders", "shopping_bag"),
        ("orders.refundrequest", "Refund requests", "assignment_return"),
        ("orders.product", "Products", "inventory_2"),
    ),
    "Access management": (
        ("orders.user", "Users", "group"),
        ("auth.group", "Groups", "admin_panel_settings"),
    ),
}


def sidebar(request: HttpRequest) -> list[SidebarGroup]:
    links: dict[str, str] = {}
    for app in admin.site.get_app_list(request):
        for model_info in app["models"]:
            # Staff with only add permission can't open the list page.
            url = model_info["admin_url"] or model_info["add_url"]
            if url:
                model_label = model_info["model"]._meta.label_lower
                links[model_label] = url

    dashboard: SidebarItem = {
        "title": "Dashboard",
        "icon": "dashboard",
        "link": reverse("admin:index"),
    }
    navigation: list[SidebarGroup] = [{"items": [dashboard]}]
    for title, entries in SECTIONS.items():
        items: list[SidebarItem] = [
            {"title": name, "icon": icon, "link": links[label]}
            for label, name, icon in entries
            if label in links
        ]
        if items:
            navigation.append({"title": title, "separator": True, "items": items})
    return navigation
