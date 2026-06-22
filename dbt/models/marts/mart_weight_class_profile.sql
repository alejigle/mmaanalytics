select
    wc.weight_class,
    wc.gender,
    count(*) as fights,
    avg(case when f.is_finish then 1.0 else 0.0 end) as finish_rate,
    avg(case when f.is_ko then 1.0 else 0.0 end) as knockout_rate,
    avg(case when f.is_submission then 1.0 else 0.0 end) as submission_rate,
    avg(case when f.is_decision then 1.0 else 0.0 end) as decision_rate,
    avg(f.elapsed_seconds) / 60.0 as avg_fight_minutes
from {{ ref('stg_fights') }} f
join dim_weight_classes wc on f.weight_class_key = wc.weight_class_key
group by wc.weight_class, wc.gender
