-- Grain: year x institution x section x spending nature. Amounts in Ariary.
select
    annee,
    institution_id,
    secteur,
    section,
    is_operation_ordre,
    nature,
    categorie,
    financement,
    version_texte,
    sum(montant_ariary) as montant_ariary
from {{ ref('int_depenses_institutions') }}
group by annee, institution_id, secteur, section, is_operation_ordre, nature, categorie, financement, version_texte
