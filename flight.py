
import numpy as np


def calculate_flight(magnitude, depth, distance, altitude):

    # 진원까지의 거리 (km)
    radius = np.sqrt(depth**2 + distance**2)

    # 교육용 지반 진동 속도 추정 모델
    # 규모 5.0, 진원 거리 20km에서 0.005m/s를 가정
    ground_velocity = (
        0.005
        * 10**(0.75 * (magnitude - 5))
        * (20 / radius)
    )

    # 파동 도달 시간
    ground_arrival = radius / 3.5
    air_arrival = ground_arrival + altitude / 343

    # 대기 밀도의 단순화 모델
    rho_ground = 1.225
    rho_air = rho_ground * np.exp(-altitude / 8500)

    # 항공기 조건 (가상의 여객기)
    aircraft_mass = 65000
    wing_area = 125
    flight_speed = 230
    lift_slope = 5.0

    # 시간 배열
    time = np.linspace(0, air_arrival + 12, 2400)

    # 지면의 진동 및 대기 압력파를 위한 모형 파형
    def pulse(arrival):
        tau = time - arrival
        envelope = np.zeros_like(time)

        mask = (tau >= 0) & (tau <= 8)

        envelope[mask] = np.sin(
            np.pi * tau[mask] / 8
        )**2

        wave = envelope * np.sin(2 * np.pi * tau)

        return wave / max(np.max(np.abs(wave)), 1e-12)

    # 지면의 수직 운동 속도
    ground_wave = ground_velocity * pulse(ground_arrival)

    # 지면의 가속도
    ground_acceleration = np.gradient(
        ground_wave, time
    )

    # 대기 중 수직 운동 속도
    # 감쇠가 없는 수직 평면파의 에너지 흐름 보존 가정
    air_velocity = (
        ground_velocity
        * np.sqrt(rho_ground / rho_air)
        * pulse(air_arrival)
    )

    # 대기 압력 변화
    pressure = rho_air * 343 * air_velocity

    # 양력 변화와 항공기 수직 가속도
    lift_change = (
        0.5
        * rho_air
        * flight_speed
        * wing_area
        * lift_slope
        * air_velocity
    )

    flight_acceleration = lift_change / aircraft_mass

    if altitude == 0:
        acceleration = ground_acceleration
    else:
        acceleration = flight_acceleration

    return {
        "time": time,
        "acceleration": acceleration,
        "ground_acceleration": ground_acceleration,
        "peak_acceleration": np.max(np.abs(acceleration)),
        "ground_peak": np.max(np.abs(ground_acceleration)),
        "pressure": np.max(np.abs(pressure)),
        "ground_arrival": ground_arrival,
        "air_arrival": air_arrival,
        "ground_velocity": ground_velocity
    }
