# core/filters.py
import django_filters
from django.db.models import Q, TextField, Value
from django.db.models.functions import Replace
from .models import LexicalEntry, Subcategory, Region


def _fold_yo(expr):
    """Выражение с зафолженной ё (ё→е, Ё→Е) — сравнение без нормализации
    данных в базе: «беленый» находит «белёный». output_field обязателен:
    колонки TextField, а Value — CharField, без него Django не выводит тип."""
    for src, dst in (('ё', 'е'), ('Ё', 'Е')):
        expr = Replace(expr, Value(src), Value(dst), output_field=TextField())
    return expr


def _fold_yo_text(text):
    return (text or '').replace('ё', 'е').replace('Ё', 'Е')


class LexicalEntryFilter(django_filters.FilterSet):
    # Поиск по слову (регистронезависимый, частичное совпадение, ё=е)
    word = django_filters.CharFilter(method='filter_word')

    def filter_word(self, queryset, name, value):
        folded = _fold_yo_text(value)
        return queryset.annotate(
            _word_folded=_fold_yo('word'),
            _form_folded=_fold_yo('lexical_forms__form'),
        ).filter(
            Q(_word_folded__icontains=folded) | Q(_form_folded__icontains=folded)
        ).distinct()
    
    # Фильтр по подкатегориям (множественный выбор)
    subcategories = django_filters.ModelMultipleChoiceFilter(
        field_name='senses__subcategories__name',
        queryset=Subcategory.objects.all(),
        to_field_name='name'
    )
    
    # Фильтр по регионам (через Sense → Text → Region)
    regions = django_filters.ModelMultipleChoiceFilter(
        field_name='senses__texts__region__name',
        queryset=Region.objects.all(),
        to_field_name='name'
    )
    
    # Фильтр по частям речи
    part_of_speech = django_filters.MultipleChoiceFilter(
        field_name='part_of_speech',
        choices=lambda: LexicalEntry.objects.values_list('part_of_speech', 'part_of_speech')
                              .distinct()
                              .exclude(part_of_speech__isnull=True)
                              .exclude(part_of_speech=''),
    )
    
    class Meta:
        model = LexicalEntry
        fields = ['word', 'subcategories', 'regions', 'part_of_speech']