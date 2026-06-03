# ============================================================
#   ui/user_panel.py  —  Geriye dönük uyumluluk shim'i
#
#   Bu modülün içeriği ui/customer_panel.py'ye taşındı.
#   Eski "from ui.user_panel import UserPanel" çağrılarını
#   bozmamak için CustomerPanel'i UserPanel adıyla yeniden
#   ihraç ediyoruz.
# ============================================================

from ui.customer_panel import CustomerPanel as UserPanel  # noqa: F401

__all__ = ["UserPanel"]
