from calendar import week
from multiprocessing.reduction import register

from django import  template
from django.utils import timezone

register = template.Library()
@register.filter
def time_ago(dt):
    if not dt:
        return ""
    now = timezone.now()
    diff = now-dt
    seconde = diff.total_seconds()
    if seconde < 60:
            return " A l'instant"
    elif seconde < 3600:
        minutes = int(seconde//60)
        return f"{minutes}min"
    elif seconde < 86400:
        heure = int(seconde//3600)
        return f"{heure}h"
    elif diff.days < 7:
        return f"{diff.days}j"
    elif diff.days<30:
        weeks = diff.days //7
        return f"{weeks}sem"
    else:
        return dt.strftime("%d/%m%Y")

@register.filter
def avatar_color(username):
    colors = ['#FF6B6B', '#4ECDC4', '#45B7D1','#FFA07A', '#98D8C8', '#F7DC6F','#BB8FCE', '#6C5CE7', '#FD79A8' ,'#90D8C8','#98C8',]
    colors = ['#FF6B6B', '#4ECDC4', '#45B7D1','#FFA07A', '#98D8C8', '#F7DC6F','#BB8FCE', '#6C5CE7', '#FD79A8' ,'#90D8C8','#69CEC8''#69CEDF','#46CEC8', ]
    return colors[hash(username) % len(colors)]

@register.filter
def first_letter(username):
    return  username[:2].upper()if username else '?'

