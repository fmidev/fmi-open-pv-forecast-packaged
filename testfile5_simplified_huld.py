import datetime

import numpy
import pandas as pd
from matplotlib import pyplot as plt

import fmi_pv_forecaster as pvfc


pvfc.set_location(60,25)

pvfc.set_angles(35, 180)

pvfc.set_extended_output(True)

pvfc.set_extended_output(True)

pvfc.set_snow_sliding(True)

pvfc.set_default_air_temp(40)

# huld constants
k1 = -0.017162
k2 = -0.040289
k3 = -0.004681
k4 = 0.000148
k5 = 0.000169
k6 = 0.000005

# efficiency limits
min_efficiency = 0.5
max_efficiency = 1.0

T_diff_efficiency = -0.004

def __estimate_output_simple_huld(absorbed_radiation: float, panel_temp: float):
    nrad = absorbed_radiation / 1000.0
    Tdiff = panel_temp - 25
    base = 1

    part_k1 = k1 * numpy.log(nrad)
    part_k2 = k2 * (numpy.log(nrad) ** 2)

    temperature_part = T_diff_efficiency * Tdiff

    efficiency = base + part_k1 + part_k2 + temperature_part

    return efficiency


def __estimate_output(absorbed_radiation: float, panel_temp: float) -> numpy.floating:
    nrad = absorbed_radiation / 1000.0
    Tdiff = panel_temp - 25
    base = 1

    part_k1 = k1 * numpy.log(nrad)
    part_k2 = k2 * (numpy.log(nrad) ** 2)

    temperature_part = Tdiff * (k3 + k4 * numpy.log(nrad) + k5 * (numpy.log(nrad) ** 2))+ k6 * (Tdiff ** 2)

    efficiency = base + part_k1 + part_k2 + temperature_part
    # huld efficiencies can be negative, fixing that here

    return efficiency



def print_full(x: pd.DataFrame):
    """
    Prints a dataframe without leaving any columns or rows out. Useful for debugging.
    """

    pd.set_option('display.max_rows', None)
    pd.set_option('display.max_columns', None)
    pd.set_option('display.width', 1400)
    pd.set_option('display.float_format', '{:10,.2f}'.format)
    pd.set_option('display.max_colwidth', None)
    print(x)
    pd.reset_option('display.max_rows')
    pd.reset_option('display.max_columns')
    pd.reset_option('display.width')
    pd.reset_option('display.float_format')
    pd.reset_option('display.max_colwidth')





data4 = pvfc.get_default_clearsky_forecast(timestep=1)

pvfc.set_output_model("simplified huld")
pvfc.set_simplified_huld_temp_coefficient(-0.004)
data5 = pvfc.get_default_clearsky_forecast(timestep=1)

pvfc.set_output_model("simplified huld")
pvfc.set_simplified_huld_temp_coefficient(-0.005)
data6 = pvfc.get_default_clearsky_forecast(timestep=1)




# plotting forecast
fig, ax = plt.subplots(layout='constrained')

plt.scatter(data4.index, data4["output"], label="Clearsky Huld(2011 params)", color="#303193", s= 4)
plt.plot(data5.index, data5["output"], label="Clearsky simplified huld -0.004/°C", color="green")
plt.plot(data6.index, data6["output"], label="Clearsky simplified huld -0.005/°C", color="red")


# adding axis labels, titles and other text elements
ax.set_xlabel("Time")
ax.set_ylabel("Power(W)")

timenow = datetime.datetime.now()
timenow_string = datetime.datetime.fromtimestamp(timenow.timestamp()).strftime('%Y-%m-%d %H:%M')
plt.title("PV Forecast - " + timenow_string)

plt.legend(loc='upper right')

# showing plot
plt.show()
