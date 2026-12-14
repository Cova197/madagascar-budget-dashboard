-- One row per stable institution. Attributes (name, sector, type) come from the label used
-- in the most recent law: e.g. the Gendarmerie is a "ministère délégué" in 2025.
with libelles as (
    select
        institution_id,
        libelle_source,
        max(annee) as derniere_annee,
        min(annee) as premiere_annee
    from {{ ref('int_depenses_institutions') }}
    group by institution_id, libelle_source
),

dernier as (
    select *
    from libelles
    qualify row_number() over (partition by institution_id order by derniere_annee desc) = 1
),

annees as (
    select institution_id, min(premiere_annee) as premiere_annee
    from libelles
    group by institution_id
)

select
    d.institution_id,
    m.institution_nom,
    m.secteur,
    m.type_institution,
    d.libelle_source as dernier_libelle_officiel,
    a.premiere_annee,
    d.derniere_annee
from dernier as d
inner join annees as a using (institution_id)
inner join {{ ref('institution_mapping') }} as m using (libelle_source)
