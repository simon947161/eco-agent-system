This README file was generated on 2023-12-07 by Manuel Verdnik.
Last updated: 2023-12-07.

-------------------
GENERAL INFORMATION
-------------------
// Title of Dataset: Replication data for: Vereinfachtes Simulationsmodell einer NH3-HTWP in einem  Molkereibetrieb
// DOI: https://doi.org/10.5281/zenodo.10286918
// Contact Information

     // Name: Manuel Verdnik
     // Institution: Institute of Thermal Engineering, Graz University of Technology
     // Email: manuel.verdnik@tugraz.at
     // ORCID: 0000-0002-2587-6071

// Contributors: Manuel Verdnik, Philipp Eliskases, René Rieberer
// Kind of data: Data files (.csv) and figures (.png)
// Date of data collection/generation: 2021-05-25 - 2023-08-30
// Funding sources:  This work is based on the contents of the exploratory project "DySiWiP - Dynamic simulation models for high-temperature heat pumps for overall system simulations of industrial processes" (FFG project no. 881124) and was carried out within the framework of the EU project "ENOUGH - European Food Chain Supply to reduce GHG emission by 2050". This project received funding from the Horizon 2020 Framework Programme for Research and Innovation of the European Union (project no. 101036588).


// Description of dataset: 
This dataset contains the data of the publication:
Verdnik, M., Eliskases, P., Rieberer, R., 2023. Vereinfachtes Simulationsmodell einer NH3-HTWP in einem Molkereibetrieb Proc. Deutsche Kälte-Klima-Tagung 2023, Hannover, Germany, DOI: 10.5281/zenodo.10287122

--------------------------
METHODOLOGICAL INFORMATION
--------------------------
The investigated system at the dairy (see '01_Figure_1_System_Layout.png') consisting of a chiller, an integrated HTHP, thermal storage and a Cleaning-In-Place (CIP)-System was modeled using the software Engineering Equation Solver (EES) (see publication above for detailed information).
This dataset includes the results from a simplified simulation model of the system in a dairy, as well as experimental data used for the validation of the simulation model.

--------------------
DATA & FILE OVERVIEW
--------------------

00_README.txt
01_Figure_1_System_layout_sensor_positions.png
02_Transient_operation_simulation_and_experiment.csv
03_Figure_4_Transient_operation_simulation_and_experiment.png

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
DESUP			Desuperheater
EXV			Electric expansion valve
FI			Frequency inverter
HP			High pressure
HTHP			High-temperature heat pump
in			Inlet
LP			Low pressure
exp			experimentally
MP			medium pressure
n			Rotational speed [rpm]
out			Outlet
P			Electric power consumption [kW]
Q_dot			Heating/cooling capacity [kW]
rec			Receiver
SI			Heat sink
sim			Simulation
SO			Heat source
Stor			Thermal storage
SUBC			Subcooler
t			Temperature [°C]
tau			Time

-----------------------------------------
DATA-SPECIFIC INFORMATION FOR: 03_Transient_operation_simulation_and_experiment.csv
-----------------------------------------
The file lists the measured values and simulations results of the simplified simulation model (HTHP model based on second law efficiency) for transient operation of the system depicted in figure 4.
Please note that comma (,) is used as decimal separator for these datasets.
The file is structured with 9 colums:

Time (Time), [s]
Q_dot_SI_sim (Heating capacity of the HTHP, simulation result), [kW]
Q_dot_SI_exp (Heating capacity of the HTHP, measured value), [kW]
t_CIP_in_sim (Inlet temperature into the CIP-System, simulation result), [°C]
t_CIP_in_exp (Inlet temperature into the CIP-System, measured value), [°C]
t_CIP_Stor_3_sim (Temperature of thermal storage, level 3, simulation result), [°C]
t_CIP_Stor_3_exp (Temperature of thermal storage, level 3, measured value), [°C]
t_CIP_Stor_2_sim (Temperature of thermal storage, level 2, simulation result), [°C]
t_CIP_Stor_2_exp (Temperature of thermal storage, level 2, measured value), [°C]

--------------------------
SHARING/ACCESS INFORMATION
--------------------------
Use citation as recommended by the repository for use of this dataset. See repository for license type.


