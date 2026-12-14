-- For each year, the sum of every line must equal the TOTAL GENERAL printed in the law
-- (stored by the extraction in lfi_controles). Tolerance: 1 thousand Ariary of rounding.
with calcule as (
    select annee, sum(montant_ariary) / 1000 as total_milliers
    from {{ ref('fct_budget') }}
    group by annee
),

loi as (
    select annee, attendu as total_milliers
    from {{ source('lfi_raw', 'lfi_controles') }}
    where controle = 'total_general' and detail = 'total'
)

select
    loi.annee,
    loi.total_milliers      as total_loi,
    calcule.total_milliers  as total_calcule
from loi
left join calcule using (annee)
where calcule.total_milliers is null
   or abs(calcule.total_milliers - loi.total_milliers) > 1
