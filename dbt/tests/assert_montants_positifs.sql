-- Credits opened by a finance law are never negative.
select *
from {{ ref('fct_budget') }}
where montant_ariary < 0
