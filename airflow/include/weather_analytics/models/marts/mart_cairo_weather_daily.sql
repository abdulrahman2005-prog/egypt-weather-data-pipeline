SELECT
    CAST(weather_date AS DATE) AS weather_day,

    AVG(temperature) AS avg_temperature,

    MIN(temperature) AS min_temperature,

    MAX(temperature) AS max_temperature,

    AVG(humidity) AS avg_humidity,

    SUM(rain) AS total_rain,

    AVG(wind_speed) AS avg_wind_speed

FROM {{ ref('stg_cairo_weather') }}

GROUP BY
    CAST(weather_date AS DATE)