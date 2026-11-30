

This README file was generated on 2025-02-04 by Michael Wernhart.
Last updated: 2025-02-04.

-------------------
GENERAL INFORMATION
-------------------
// Title of Dataset: Replication Data for: A comparison of simplified modeling approaches and simulation quality of an industrial R717-HTHP
// DOI: https://doi.org/10.5281/zenodo.14802917
// Contact Information

     // Name: Michael Wernhart
     // Institution: Institute of Thermal Engineering, Graz University of Technology
     // Email: michael.wernhart@tugraz.at
     // ORCID: 0000-0003-1167-1849

// Contributors: Michael Wernhart, Manuel Verdnik, Gerhard Pertiller, René Rieberer
// Kind of data: Excel worksheet (.xlsx) and figures (.png)
// Date of data collection/generation: 2021-05-25 - 2024-08-01
// Funding sources:  This work was carried out within the EU project "ENOUGH - European Food Chain Supply to reduce GHG emission by 2050". This project received funding from the Horizon 2020 Framework Programme for Research and Innovation of the European Union (project no. 101036588).



// Description of dataset: 
This dataset contains the data of the publication:
Wernhart, M., Verdnik, M., Pertiller, G., & Rieberer, R. (2024). A comparison of simplified modeling approaches and simulation quality of an industrial R717-HTHP. 16th IIR Gustav Lorentzen Conference on Natural Refrigerants, College Park, USA. https://doi.org/10.18462/iir.gl2024.1277 (https://zenodo.org/records/14216859)
--------------------------
METHODOLOGICAL INFORMATION
--------------------------
The investigated chiller & HTHP at the dairy (see '02_Simplified_scheme_of_the_chiller_a_HTHP_incl_th_diagram.png') was modeled using the software DYMOLA and Engineering Equation Solver (EES) (see publication above for detailed information).
This dataset includes the boundary conditions for measurement and simulation as well as results from a component based simulation model (using UA values for the calculation of heat transfer) and a simplified simulation model using second law efficiencies for the chiller and the HTHP as well as experimental data used for the validation of the simulation models.

--------------------
DATA & FILE OVERVIEW
--------------------

00_README.txt
01_DATA_Boundary_Conditions_and_meas_vs_sim_eval.xlsx
02_Simplified_scheme_of_the_chiller_a_HTHP_incl_th_diagram.png
03_Qdot_CH_SO_meas-vs-Qdot_CH_SO_sim.png
04_P_CH_COMP_meas-vs-P_CH_COMP_sim.png
05_COP_C_meas-vs-COP_C_sim.png
06_n_CH_COMP_meas-vs-n_CH_COMP_sim.png
07_Qdot_HP_SI_meas-vs-Qdot_HP_SI_sim.png
08_P_HP_COMP_meas-vs-P_HP_COMP_sim.png
09_COP_H_meas-vs-COP_H_sim.png
10_COP_OV_meas-vs-COP_OV_sim.png
11_Qdot_HP_DESUP_meas-vs-Qdot_HP_DESUP_sim
12_Qdot_HP_CON_meas-vs-Qdot_HP_CON_sim.png
13_Qdot_HP_SUBC_meas-vs-Qdot_HP_SUBC_sim
14_p_HP_cond_meas-vs-p_HP_cond_sim.png


-----------------------------------------
DATA-SPECIFIC INFORMATION FOR: Common
-----------------------------------------

Nomenclature
1CH…13CH		State point chiller
1HP…13HP		State point heat pump
CH			Chiller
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
p			Pressure [bar]
Qdot			Heating/cooling capacity [kW]
rec			Receiver
SI			Heat sink
sim			Simulation
SO			Heat source
SUBC			Subcooler
t			Temperature [°C]
T			Temperatur [K]


--------------------------
SHARING/ACCESS INFORMATION
--------------------------
Use citation as recommended by the repository for use of this dataset. See repository for license type.


