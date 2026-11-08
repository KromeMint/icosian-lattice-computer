------------------------------------------------------------------------------------------------
| Timer Settings
| --------------
------------------------------------------------------------------------------------------------

  Enable Multi Corner Analysis               :  Yes
  Enable Pessimism Removal                   :  Yes
  Pessimism Removal Resolution               :  Nearest Common Node
  Enable Input Delay Default Clock           :  No
  Enable Preset / Clear Arcs                 :  No
  Disable Flight Delays                      :  No
  Ignore I/O Paths                           :  No
  Timing Early Launch at Borrowing Latches   :  No
  Borrow Time for Max Delay Exceptions       :  Yes
  Merge Timing Exceptions                    :  Yes
  Inter-SLR Compensation                     :  Conservative

  Corner  Analyze    Analyze    
  Name    Max Paths  Min Paths  
  ------  ---------  ---------  
  Slow    Yes        Yes        
  Fast    Yes        Yes        


------------------------------------------------------------------------------------------------
| Report Methodology
| ------------------
------------------------------------------------------------------------------------------------

No report available as report_methodology has not been run prior. Run report_methodology on the current design for the summary of methodology violations.



check_timing report

Table of Contents
-----------------
1. checking no_clock (0)
2. checking constant_clock (0)
3. checking pulse_width_clock (0)
4. checking unconstrained_internal_endpoints (0)
5. checking no_input_delay (28)
6. checking no_output_delay (28)
7. checking multiple_clock (0)
8. checking generated_clocks (0)
9. checking loops (0)
10. checking partial_input_delay (0)
11. checking partial_output_delay (0)
12. checking latch_loops (0)

1. checking no_clock (0)
------------------------
 There are 0 register/latch pins with no clock.


2. checking constant_clock (0)
------------------------------
 There are 0 register/latch pins with constant_clock.


3. checking pulse_width_clock (0)
---------------------------------
 There are 0 register/latch pins which need pulse_width check


4. checking unconstrained_internal_endpoints (0)
------------------------------------------------
 There are 0 pins that are not constrained for maximum delay.

 There are 0 pins that are not constrained for maximum delay due to constant clock.


5. checking no_input_delay (28)
-------------------------------
 There are 28 input ports with no input delay specified. (HIGH)

 There are 0 input ports with no input delay but user has a false path constraint.


6. checking no_output_delay (28)
--------------------------------
 There are 28 ports with no output delay specified. (HIGH)

 There are 0 ports with no output delay but user has a false path constraint

 There are 0 ports with no output delay but with a timing clock defined on it or propagating through it


7. checking multiple_clock (0)
------------------------------
 There are 0 register/latch pins with multiple clocks.


8. checking generated_clocks (0)
--------------------------------
 There are 0 generated clocks that are not connected to a clock source.


9. checking loops (0)
---------------------
 There are 0 combinational loops in the design.


10. checking partial_input_delay (0)
------------------------------------
 There are 0 input ports with partial input delay specified.


11. checking partial_output_delay (0)
-------------------------------------
 There are 0 ports with partial output delay specified.


12. checking latch_loops (0)
----------------------------
 There are 0 combinational latch loops in the design through latch input



------------------------------------------------------------------------------------------------
| Design Timing Summary
| ---------------------
------------------------------------------------------------------------------------------------

    WNS(ns)      TNS(ns)  TNS Failing Endpoints  TNS Total Endpoints      WHS(ns)      THS(ns)  THS Failing Endpoints  THS Total Endpoints     WPWS(ns)     TPWS(ns)  TPWS Failing Endpoints  TPWS Total Endpoints  
    -------      -------  ---------------------  -------------------      -------      -------  ---------------------  -------------------     --------     --------  ----------------------  --------------------  
     -0.632       -3.258                     12                   28        0.228        0.000                      0                   28        0.725        0.000                       0                    56  


Timing constraints are not met.


------------------------------------------------------------------------------------------------
| Clock Summary
| -------------
------------------------------------------------------------------------------------------------

Clock  Waveform(ns)         Period(ns)      Frequency(MHz)
-----  ------------         ----------      --------------
clk    {0.000 1.000}        2.000           500.000         


------------------------------------------------------------------------------------------------
| Intra Clock Table
| -----------------
------------------------------------------------------------------------------------------------

Clock             WNS(ns)      TNS(ns)  TNS Failing Endpoints  TNS Total Endpoints      WHS(ns)      THS(ns)  THS Failing Endpoints  THS Total Endpoints     WPWS(ns)     TPWS(ns)  TPWS Failing Endpoints  TPWS Total Endpoints  
-----             -------      -------  ---------------------  -------------------      -------      -------  ---------------------  -------------------     --------     --------  ----------------------  --------------------  
clk                -0.632       -3.258                     12                   28        0.228        0.000                      0                   28        0.725        0.000                       0                    56  


------------------------------------------------------------------------------------------------
| Inter Clock Table
| -----------------
------------------------------------------------------------------------------------------------

From Clock    To Clock          WNS(ns)      TNS(ns)  TNS Failing Endpoints  TNS Total Endpoints      WHS(ns)      THS(ns)  THS Failing Endpoints  THS Total Endpoints  
----------    --------          -------      -------  ---------------------  -------------------      -------      -------  ---------------------  -------------------  


------------------------------------------------------------------------------------------------
| Other Path Groups Table
| -----------------------
------------------------------------------------------------------------------------------------

Path Group    From Clock    To Clock          WNS(ns)      TNS(ns)  TNS Failing Endpoints  TNS Total Endpoints      WHS(ns)      THS(ns)  THS Failing Endpoints  THS Total Endpoints  
----------    ----------    --------          -------      -------  ---------------------  -------------------      -------      -------  ---------------------  -------------------  


------------------------------------------------------------------------------------------------
| Timing Details
| --------------
------------------------------------------------------------------------------------------------


---------------------------------------------------------------------------------------------------
From Clock:  clk
  To Clock:  clk

Setup :           12  Failing Endpoints,  Worst Slack       -0.632ns,  Total Violation       -3.258ns
Hold  :            0  Failing Endpoints,  Worst Slack        0.228ns,  Total Violation        0.000ns
PW    :            0  Failing Endpoints,  Worst Slack        0.725ns,  Total Violation        0.000ns
---------------------------------------------------------------------------------------------------


Max Delay Paths
--------------------------------------------------------------------------------------
Slack (VIOLATED) :        -0.632ns  (required time - arrival time)
  Source:                 b0_reg[1]/C
                            (rising edge-triggered cell FDRE clocked by clk  {rise@0.000ns fall@1.000ns period=2.000ns})
  Destination:            yb_reg[13]/D
                            (rising edge-triggered cell FDRE clocked by clk  {rise@0.000ns fall@1.000ns period=2.000ns})
  Path Group:             clk
  Path Type:              Setup (Max at Slow Process Corner)
  Requirement:            2.000ns  (clk rise@2.000ns - clk rise@0.000ns)
  Data Path Delay:        2.629ns  (logic 1.504ns (57.208%)  route 1.125ns (42.792%))
  Logic Levels:           10  (CARRY8=5 LUT1=1 LUT2=2 LUT3=1 LUT4=1)
  Clock Path Skew:        -0.011ns (DCD - SCD + CPR)
    Destination Clock Delay (DCD):    0.030ns = ( 2.030 - 2.000 ) 
    Source Clock Delay      (SCD):    0.041ns
    Clock Pessimism Removal (CPR):    0.000ns
  Clock Uncertainty:      0.035ns  ((TSJ^2 + TIJ^2)^1/2 + DJ) / 2 + PE
    Total System Jitter     (TSJ):    0.071ns
    Total Input Jitter      (TIJ):    0.000ns
    Discrete Jitter          (DJ):    0.000ns
    Phase Error              (PE):    0.000ns

    Location             Delay type                Incr(ns)  Path(ns)    Netlist Resource(s)
  -------------------------------------------------------------------    -------------------
                         (clock clk rise edge)        0.000     0.000 r  <hidden>
                                                      0.000     0.000 r  clk
                         net (fo=55, unset)           0.041     0.041    clk
                         FDRE                                         r  b0_reg[1]/C
  -------------------------------------------------------------------    -------------------
                         FDRE (Prop_FDRE_C_Q)         0.114     0.155 f  b0_reg[1]/Q
                         net (fo=17, unplaced)        0.199     0.354    u/Q[1]
                         LUT1 (Prop_LUT1_I0_O)        0.057     0.411 r  u/yb[7]_i_43/O
                         net (fo=1, unplaced)         0.030     0.441    u/yb[7]_i_43_n_0
                         CARRY8 (Prop_CARRY8_S[1]_O[6])
                                                      0.313     0.754 r  u/yb_reg[7]_i_28/O[6]
                         net (fo=3, unplaced)         0.157     0.911    u/yb_reg[7]_i_28_n_9
                         LUT3 (Prop_LUT3_I2_O)        0.093     1.004 r  u/yb[7]_i_26/O
                         net (fo=2, unplaced)         0.184     1.188    u/yb[7]_i_26_n_0
                         LUT4 (Prop_LUT4_I3_O)        0.060     1.248 r  u/yb[7]_i_29/O
                         net (fo=1, unplaced)         0.029     1.277    u/yb[7]_i_29_n_0
                         CARRY8 (Prop_CARRY8_S[7]_CO[7])
                                                      0.183     1.460 r  u/yb_reg[7]_i_25/CO[7]
                         net (fo=1, unplaced)         0.006     1.466    u/yb_reg[7]_i_25_n_0
                         CARRY8 (Prop_CARRY8_CI_O[1])
                                                      0.106     1.572 r  u/yb_reg[13]_i_32/O[1]
                         net (fo=1, unplaced)         0.209     1.781    u/yb_reg[13]_i_32_n_14
                         LUT2 (Prop_LUT2_I1_O)        0.057     1.838 r  u/yb[13]_i_30/O
                         net (fo=1, unplaced)         0.030     1.868    u/yb[13]_i_30_n_0
                         CARRY8 (Prop_CARRY8_S[1]_O[2])
                                                      0.179     2.047 r  u/yb_reg[13]_i_25/O[2]
                         net (fo=1, unplaced)         0.211     2.258    u/PCIN[10]
                         LUT2 (Prop_LUT2_I1_O)        0.056     2.314 r  u/yb[13]_i_6/O
                         net (fo=1, unplaced)         0.037     2.351    u/yb[13]_i_6_n_0
                         CARRY8 (Prop_CARRY8_S[2]_O[5])
                                                      0.286     2.637 r  u/yb_reg[13]_i_1/O[5]
                         net (fo=1, unplaced)         0.033     2.670    u_n_0
                         FDRE                                         r  yb_reg[13]/D
  -------------------------------------------------------------------    -------------------

                         (clock clk rise edge)        2.000     2.000 r  <hidden>
                                                      0.000     2.000 r  clk
                         net (fo=55, unset)           0.030     2.030    clk
                         FDRE                                         r  yb_reg[13]/C
                         clock pessimism              0.000     2.030    <hidden>
                         clock uncertainty           -0.035     1.995    <hidden>
                         FDRE (Setup_FDRE_C_D)        0.043     2.038    yb_reg[13]
  -------------------------------------------------------------------
                         required time                          2.038    <hidden>
                         arrival time                          -2.670    <hidden>
  -------------------------------------------------------------------
                         slack                                 -0.632    <hidden>





Min Delay Paths
--------------------------------------------------------------------------------------
Slack (MET) :             0.228ns  (arrival time - required time)
  Source:                 a0_reg[1]/C
                            (rising edge-triggered cell FDRE clocked by clk  {rise@0.000ns fall@1.000ns period=2.000ns})
  Destination:            yb_reg[2]/D
                            (rising edge-triggered cell FDRE clocked by clk  {rise@0.000ns fall@1.000ns period=2.000ns})
  Path Group:             clk
  Path Type:              Hold (Min at Fast Process Corner)
  Requirement:            0.000ns  (clk rise@0.000ns - clk rise@0.000ns)
  Data Path Delay:        0.279ns  (logic 0.139ns (49.821%)  route 0.140ns (50.179%))
  Logic Levels:           2  (CARRY8=2)
  Clock Path Skew:        0.007ns (DCD - SCD - CPR)
    Destination Clock Delay (DCD):    0.021ns
    Source Clock Delay      (SCD):    0.014ns
    Clock Pessimism Removal (CPR):    -0.000ns

    Location             Delay type                Incr(ns)  Path(ns)    Netlist Resource(s)
  -------------------------------------------------------------------    -------------------
                         (clock clk rise edge)        0.000     0.000 r  <hidden>
                                                      0.000     0.000 r  clk
                         net (fo=55, unset)           0.014     0.014    clk
                         FDRE                                         r  a0_reg[1]/C
  -------------------------------------------------------------------    -------------------
                         FDRE (Prop_FDRE_C_Q)         0.084     0.098 r  a0_reg[1]/Q
                         net (fo=17, unplaced)        0.066     0.164    u/ya_reg[13]_i_42_0[1]
                         CARRY8 (Prop_CARRY8_S[1]_O[1])
                                                      0.020     0.184 r  u/yb_reg[7]_i_2/O[1]
                         net (fo=2, unplaced)         0.066     0.250    u/P[1]
                         CARRY8 (Prop_CARRY8_DI[1]_O[2])
                                                      0.035     0.285 r  u/yb_reg[7]_i_1/O[2]
                         net (fo=1, unplaced)         0.008     0.293    u_n_11
                         FDRE                                         r  yb_reg[2]/D
  -------------------------------------------------------------------    -------------------

                         (clock clk rise edge)        0.000     0.000 r  <hidden>
                                                      0.000     0.000 r  clk
                         net (fo=55, unset)           0.021     0.021    clk
                         FDRE                                         r  yb_reg[2]/C
                         clock pessimism              0.000     0.021    <hidden>
                         FDRE (Hold_FDRE_C_D)         0.044     0.065    yb_reg[2]
  -------------------------------------------------------------------
                         required time                         -0.065    <hidden>
                         arrival time                           0.293    <hidden>
  -------------------------------------------------------------------
                         slack                                  0.228    <hidden>





Pulse Width Checks
--------------------------------------------------------------------------------------
Clock Name:         clk
Waveform(ns):       { 0.000 1.000 }
Period(ns):         2.000
Sources:            { clk }

Check Type        Corner  Lib Pin  Reference Pin  Required(ns)  Actual(ns)  Slack(ns)  Location  Pin
Min Period        n/a     FDRE/C   n/a            0.550         2.000       1.450                a0_reg[0]/C
Low Pulse Width   Slow    FDRE/C   n/a            0.275         1.000       0.725                a0_reg[0]/C
High Pulse Width  Slow    FDRE/C   n/a            0.275         1.000       0.725                a0_reg[0]/C



