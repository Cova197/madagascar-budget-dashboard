-- Attach a stable institution id and a sector to every spending line.
with depenses as (
    select * from {{ ref('stg_lfi__depenses') }}
),

mapping as (
    select * from {{ ref('institution_mapping') }}
)

select
    d.annee,
    m.institution_id,
    d.libelle_source,
    -- Sector is set per label, i.e. per year: a ministry whose perimeter changes
    -- (e.g. public works in 2021) can sit in a different sector that year.
    m.secteur,
    d.section,
    d.is_operation_ordre,
    d.nature,
    d.categorie,
    d.financement,
    d.montant_ariary,
    d.fichier_source,
    d.page_source,
    -- 2022 is only available as the bill submitted to Parliament so far.
    if(regexp_contains(d.fichier_source, r'projet'), 'projet de loi', 'loi') as version_texte
from depenses as d
inner join mapping as m using (libelle_source)
