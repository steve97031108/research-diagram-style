"""Reusable scientific figures, gallery search and editable diagram tools."""

from .drawio import Book, export, svg_check
from .figure import Figure
from .gallery import contact_sheet, import_papers, search
from .palette import choose_palette
from .plots import plot_style, save_plot

__all__ = [
    "choose_palette",
    "Book",
    "export",
    "svg_check",
    "Figure",
    "search",
    "contact_sheet",
    "import_papers",
    "save_plot",
    "plot_style",
]
