from django import template
from django.utils.safestring import mark_safe

register=template.Library()
PATHS={
    'grid':'<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>',
    'clock':'<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    'leaf':'<path d="M20 4C8 2 3 6 5 14c7 6 15 0 15-10Z"/><path d="m4 21 11-11"/>',
    'calendar':'<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M16 3v4M8 3v4M3 11h18M8 15h2M14 15h2"/>',
    'users':'<circle cx="9" cy="8" r="3"/><path d="M3 21v-3a6 6 0 0 1 12 0v3M16 5a3 3 0 0 1 0 6M18 15a5 5 0 0 1 3 4v2"/>',
    'check':'<path d="m5 12 4 4L19 6"/>',
    'approval':'<rect x="5" y="4" width="14" height="18" rx="2"/><path d="M9 4V2h6v2M9 13l2 2 4-4"/>',
    'chart':'<path d="M4 3v18h17M9 17v-5M14 17V7M19 17v-9"/>',
    'plus':'<path d="M12 5v14M5 12h14"/>',
    'chevron':'<path d="m9 5 7 7-7 7"/>',
    'download':'<path d="M12 3v12m-5-5 5 5 5-5M4 16v5h16v-5"/>',
    'logout':'<path d="M9 4H4v16h5M9 12h12m-5-5 5 5-5 5"/>',
    'settings':'<path d="m10 3-.5 3-3 1-2-1-2 4 2.5 2L5 15l-1 2 3 3 3-1 2 2 3-2 3 1 3-3-1-3 1-3-3-2-1-3-3-1Z"/><circle cx="12" cy="12" r="3"/>',
    'sun':'<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M2 12h2M20 12h2M5 5l1 1m12 12 1 1M5 19l1-1M18 6l1-1"/>',
    'office':'<rect x="4" y="3" width="16" height="18" rx="1"/><path d="M9 21v-4h6v4M8 7h1m6 0h1M8 11h1m6 0h1"/>',
    'info':'<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7h.01"/>',
    'menu':'<path d="M4 6h16M4 12h16M4 18h16"/>',
}
@register.simple_tag
def icon(name):
    path=PATHS.get(name,PATHS['grid'])
    return mark_safe(f'<svg class="icon" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{path}</svg>')
