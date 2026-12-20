
import numpy as np


def calculate_seismic(magnitude, depth, distance):

    # 진원까지의 직선거리 (km)
    radius = np.sqrt(depth**2 + distance**2)

    # 지진 방출 에너지 추정 (J)
    energy = 10**(1.5 * magnitude + 4.8)

    # P파와 S파의 속력 가정 (km/s)
    p_speed = 6.0
    s_speed = 3.5

    # 파동 도달 시간 (초)
    p_arrival = radius / p_speed
    s_arrival = radius / s_speed

    return {
        "radius": radius,
        "energy": energy,
        "p_arrival": p_arrival,
        "s_arrival": s_arrival
    }


def generate_waves(p_arrival, s_arrival):

    time = np.linspace(0, s_arrival + 20, 2000)

    p_wave = (
        np.exp(-((time - p_arrival - 2) / 1.5)**2)
        * np.sin(2 * np.pi * 2 * (time - p_arrival))
    )

    s_wave = (
        np.exp(-((time - s_arrival - 3) / 2.5)**2)
        * np.sin(2 * np.pi * (time - s_arrival))
    )

    p_wave[time < p_arrival] = 0
    s_wave[time < s_arrival] = 0

    return time, p_wave, s_wave
