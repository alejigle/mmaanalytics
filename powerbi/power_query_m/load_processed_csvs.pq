let
    // Replace this path with your local clone path before importing in Power BI Desktop.
    // Example: "C:\Repos\mma-analytics-dashboard\"
    ProjectRoot = "C:\path\to\mma-analytics-dashboard\",
    ProcessedDataFolder = Text.TrimEnd(ProjectRoot, {"\", "/"}) & "\data\processed\",

    LoadCsv = (FileName as text) as table =>
        let
            Source = Csv.Document(
                File.Contents(ProcessedDataFolder & FileName),
                [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]
            ),
            PromotedHeaders = Table.PromoteHeaders(Source, [PromoteAllScalars = true])
        in
            PromotedHeaders,

    fact_fights = LoadCsv("fact_fights.csv"),
    dim_fighters = LoadCsv("dim_fighters.csv"),
    dim_events = LoadCsv("dim_events.csv"),
    dim_weight_classes = LoadCsv("dim_weight_classes.csv"),
    dim_methods = LoadCsv("dim_methods.csv"),
    dim_locations = LoadCsv("dim_locations.csv"),
    mart_fighter_fight_results = LoadCsv("mart_fighter_fight_results.csv"),
    mart_fighter_career_metrics = LoadCsv("mart_fighter_career_metrics.csv"),
    mart_weight_class_metrics = LoadCsv("mart_weight_class_metrics.csv"),
    mart_event_metrics = LoadCsv("mart_event_metrics.csv"),
    mart_country_metrics = LoadCsv("mart_country_metrics.csv"),
    mart_historical_trends = LoadCsv("mart_historical_trends.csv"),
    mart_title_defenses = LoadCsv("mart_title_defenses.csv"),
    dim_fighter_status = LoadCsv("dim_fighter_status.csv"),
    mart_active_fighters = LoadCsv("mart_active_fighters.csv"),
    mart_recent_fights = LoadCsv("mart_recent_fights.csv"),
    mart_fighter_current_form = LoadCsv("mart_fighter_current_form.csv"),
    mart_data_freshness = LoadCsv("mart_data_freshness.csv")
in
    [
        fact_fights = fact_fights,
        dim_fighters = dim_fighters,
        dim_events = dim_events,
        dim_weight_classes = dim_weight_classes,
        dim_methods = dim_methods,
        dim_locations = dim_locations,
        mart_fighter_fight_results = mart_fighter_fight_results,
        mart_fighter_career_metrics = mart_fighter_career_metrics,
        mart_weight_class_metrics = mart_weight_class_metrics,
        mart_event_metrics = mart_event_metrics,
        mart_country_metrics = mart_country_metrics,
        mart_historical_trends = mart_historical_trends,
        mart_title_defenses = mart_title_defenses,
        dim_fighter_status = dim_fighter_status,
        mart_active_fighters = mart_active_fighters,
        mart_recent_fights = mart_recent_fights,
        mart_fighter_current_form = mart_fighter_current_form,
        mart_data_freshness = mart_data_freshness
    ]
