This README file was generated on 2023-06-30 by Manuel Verdnik.
Last updated: 2024-01-11.

-------------------
GENERAL INFORMATION
-------------------
// Title of Dataset: Replication data for: Operating Strategies of an Industrial R717 Heat Pump Recovering Waste Heat of a Chiller
// DOI: https://doi.org/10.5281/zenodo.7627820
// Contact Information

     // Name: Manuel Verdnik
     // Institution: Institute of Thermal Engineering, Graz University of Technology
     // Email: manuel.verdnik@tugraz.at
     // ORCID: 0000-0002-2587-6071

// Contributors: Manuel Verdnik, Philipp Wagner, René Rieberer
// Kind of data: Data files (.csv) and figures (.png)
// Date of data collection/generation: 2021-05-25 - 2023-08-30
// Funding sources:  This work was carried out within the EU project "ENOUGH - European Food Chain Supply to reduce GHG emission by 2050". This project received funding from the Horizon 2020 Framework Programme for Research and Innovation of the European Union (project no. 101036588).


// Description of dataset: 
This dataset contains the data of the publication:
Verdnik, M., Wagner, P., Rieberer, R., 2023. Operating Strategies of an Industrial R717 Heat Pump Recovering Waste Heat of a Chiller. Proc. International Congress of Refrigeration 2023, Paris, France

--------------------------
METHODOLOGICAL INFORMATION
--------------------------
The investigated system at the dairy (see '01_Figure_1_schematic_flow_chart_sensor_positions_overall_system.png') consisting of a chiller, an integrated HTHP, thermal storage and a Cleaning-In-Place (CIP)-System was modeled using the modelica-based TIL-Suite in Dymola (see publication above for detailed information).
This dataset includes the simulation results from a model-based analysis of the system in a dairy, as well as experimental data.

--------------------
DATA & FILE OVERVIEW
--------------------

00_README.txt
01_Figure_1_schematic_flow_chart_sensor_positions_overall_system.png
02_data_CIP_inlet_temperature_at_13_5_bar.csv
03_data_CIP_inlet_temperature_at_18_bar.csv
04_Figure_7_left_CIP_inlet_temperature_at_13_5_bar.png
05_Figure_7_right_CIP_inlet_temperature_at_18_bar.png

-----------------------------------------
DATA-SPECIFIC INFORMATION FOR: Common
-----------------------------------------

Nomenclature
1CH…13CH		State point chiller
1HP…13HP		State point heat pump
CH			Chiller
CIP			Cleaning-in-Place System
COMP			Compressor
CON			Condenser
DES			Desuperheater
EXV			Electric expansion valve
FI			Frequency inverter
h			Specific enthalpy [kJ/kg]
HP			High pressure
HTHP			High-temperature heat pump
in			Inlet
LP			Low pressure
exp			Experimentally
MP			Medium pressure
n			Rotational speed [rpm]
out			Outlet
p			Pressure [bar]
P			Electric power consumption [kW]
PF			Performance factor
Q_dot			Heating/cooling capacity [kW]
rec			Receiver
ref			Refrigerant
sat			Saturated
SI			Heat sink
sim			Simulation
SO			Heat source
Stor			Thermal storage
sub			Subcooling
SUBC			Subcooler
t			Temperature [°C]
tau			Time
V_dot			Volume flow rate [m^3/s]

-----------------------------------------
DATA-SPECIFIC INFORMATION FOR: 02_data_CIP_inlet_temperature_at_13_5_bar.csv
-----------------------------------------
The file lists the simulations results depicted in Figure 7 (left). See publication above for detailed information.
Please note that comma (,) is used as decimal separator for these datasets.
The file is structured with 4 colums:

Time (Time), [s]
t_CIP_in (Inlet temperature into CIP-System), [°C]
Q_dot_CIP (Heating capacity of the CIP-System), [kW]
n_HP (Speed of the high-pressure compressor), [rpm]

-----------------------------------------
DATA-SPECIFIC INFORMATION FOR: 03_data_CIP_inlet_temperature_at_8_bar.csv
-----------------------------------------
The file lists the simulations results depicted in Figure 7 (right). See publication above for detailed information.
Please note that comma (,) is used as decimal separator for these datasets.
The file is structured with 4 colums:

Time (Time), [s]
t_CIP_in (Inlet temperature into CIP-System), [°C]
Q_dot_CIP (Heating capacity of the CIP-System), [kW]
n_HP (Speed of the high-pressure compressor), [rpm]


--------------------------
SHARING/ACCESS INFORMATION
--------------------------
Use citation as recommended by the repository for use of this dataset. See repository for license type.


