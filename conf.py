"""Configuration settings"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Settings class, loaded from .env or environment vars"""

    model_config = SettingsConfigDict(env_file=".env")

    platformio_data_dir: str = "./compiles"
    threads_per_platformio_compile: int = 1
    cors_origins: list[str] = ["*"]
    cors_origin_regex: str | None = None
    log_level: str = "INFO"

    # Session settings
    max_sessions_per_user: int = 1
    max_total_sessions: int = 10000
    session_duration: int = 3600

    # Code and library cache settings
    max_code_caches: int = 100
    code_cache_duration: int = 3600
    # Prevent RCE via arbitrary remote libs with extra_scripts
    library_allowlist: list[str] = [
        "Leaphy Extensions@1.2.3",
        "ArduinoBLE@2.1.0",
        "List@3.0.1",
        "Servo@1.2.2",
        "https://github.com/madhephaestus/ESP32Servo#3.0.7",
        "Adafruit SSD1306@2.5",
        "LiquidCrystal_PCF8574@2.3.0",
        "Adafruit SH110X@2.1.12",
        "Adafruit_VL53L0X@1.2.4",
        "Adafruit LSM6DS@4.7.4",
        "Adafruit BMP280 Library@2.6.8",
        "Adafruit SGP30 Sensor@2.0.3",
        "Adafruit TCS34725@1.4.4",
        "SparkFun TMP102 Breakout@1.1.2",
        "FastLED@3.10.3",
        "SparkFun VL53L5CX Arduino Library@1.0.3",
        "Arduino_APDS9960@1.0.4",
        "DS3231@1.1.2",
        "painlessMesh@1.5.4",
        "AsyncTCP@3.3.2",
        "TCA9534@0.1.1",
        "Adafruit ADS1X15@2.6.2",
        "TensorFlowLite_ESP32@1.0.0",
        "TeachableAudio@1.0.1",
        "SD@1.3.0",
    ]

    # Max number of concurrent compile tasks
    max_concurrent_tasks: int = 10

    # Mail config
    mail_server: str | None = None
    mail_port: int | None = None
    mail_username: str | None = None
    mail_password: str | None = None
    mail_from: str | None = None
    mail_to: list[str] | None = None


settings = Settings()
