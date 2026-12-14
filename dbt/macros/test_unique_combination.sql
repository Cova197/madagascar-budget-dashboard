{# Generic test: no two rows share the same values for `columns` (no package needed). #}
{% test unique_combination(model, columns) %}

select
    {{ columns | join(', ') }},
    count(*) as nb_lignes
from {{ model }}
group by {{ columns | join(', ') }}
having count(*) > 1

{% endtest %}
