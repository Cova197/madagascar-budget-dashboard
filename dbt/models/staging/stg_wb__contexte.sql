-- World Bank indicators pivoted to one row per year.
select
    annee,
    max(if(indicateur = 'pib_courant_ariary', valeur, null))  as pib_courant_ariary,
    max(if(indicateur = 'population', valeur, null))          as population,
    max(if(indicateur = 'ipc_base_2010', valeur, null))       as ipc_base_2010,
    max(if(indicateur = 'inflation_pct', valeur, null))       as inflation_pct,
    max(if(indicateur = 'deflateur_pib', valeur, null))       as deflateur_pib,
    max(if(indicateur = 'taux_change_mga_usd', valeur, null)) as taux_change_mga_usd,
    max(date_extraction)                                      as date_extraction
from {{ source('lfi_raw', 'wb_contexte') }}
group by annee
