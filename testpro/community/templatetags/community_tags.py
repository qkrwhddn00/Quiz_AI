from django import template

register = template.Library()

@register.filter
def get_item(dictionary, key):
    """ 템플릿에서 딕셔너리 key로 value를 조회 (예: {{ dict|get_item:key_var }}) """
    if isinstance(dictionary, dict):
        return dictionary.get(key)
    return None