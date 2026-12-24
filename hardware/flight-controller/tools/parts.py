"""Every part on the flight controller: symbol, value, footprint and LCSC number.

Passives are 0402 unless the value or voltage needs more (noted on the sheets).
"""
R4, C4, C8 = 'Resistor_SMD:R_0402_1005Metric', 'Capacitor_SMD:C_0402_1005Metric', 'Capacitor_SMD:C_0805_2012Metric'
P = {}


def add(refs, sym, value, fp, lcsc='', mpn='', bom=True):
    for r in refs.split():
        assert r not in P, r
        P[r] = dict(sym=sym, value=value, fp=fp, lcsc=lcsc, mpn=mpn, bom=bom)


# chips
add('U1', 'FC:TPS62933', 'TPS62933DRLR', 'Package_TO_SOT_SMD:SOT-583-8', 'C3200405', 'TPS62933DRLR')
add('U2', 'FC:STM32H562RGT6', 'STM32H562RGT6', 'Package_QFP:LQFP-64_10x10mm_P0.5mm', 'C19711662', 'STM32H562RGT6')
add('U3', 'FC:BMI088', 'BMI088', 'Package_LGA:Bosch_LGA-16_4.5x3mm_P0.5mm_LayoutBorder7x1y_ClockwisePinNumbering', 'C194919', 'BMI088')
add('U4', 'FC:BMP384', 'BMP384', 'FC:BMP384_LGA-10_2x2mm', 'C5577555', 'BMP384')
add('U5', 'FC:SAM-M10Q', 'SAM-M10Q', 'FC:ublox_SAM-M10Q', 'C5443880', 'SAM-M10Q-00B')
add('U6', 'FC:W25Q128JVS', 'W25Q128JVSIQ', 'Package_SO:SOIC-8_5.3x5.3mm_P1.27mm', 'C97521', 'W25Q128JVSIQ')
add('U7', 'FC:USBLC6-2SC6', 'USBLC6-2SC6', 'Package_TO_SOT_SMD:SOT-23-6', 'C7519', 'USBLC6-2SC6')
add('U8', 'FC:TPS2121', 'TPS2121RUXR', 'Package_DFN_QFN:Texas_VQFN-HR-12_2x2.5mm_P0.5mm', 'C485916', 'TPS2121RUXR')
add('U9', 'FC:AP2112K-3.3', 'AP2112K-3.3TRG1', 'Package_TO_SOT_SMD:SOT-23-5', 'C51118', 'AP2112K-3.3TRG1')
add('U10', 'FC:74HCT125', '74HCT125PW', 'Package_SO:TSSOP-14_4.4x5mm_P0.65mm', 'C131316', '74HCT125PW,118')
# transistors and diodes
add('Q1 Q3 Q4', 'Transistor_FET:Q_NMOS_GSD', 'AO3400A', 'Package_TO_SOT_SMD:SOT-23', 'C20917', 'AO3400A')
add('Q2', 'Transistor_FET:Q_PMOS_GSD', 'AO3401A', 'Package_TO_SOT_SMD:SOT-23', 'C15127', 'AO3401A')
add('Q5', 'Transistor_FET:IRF7404', 'AO4407A', 'Package_SO:SOIC-8_3.9x4.9mm_P1.27mm', 'C16072', 'AO4407A')
add('D1', 'Device:D_Schottky', 'B5819W', 'Diode_SMD:D_SOD-123', 'C8598', 'B5819W')
add('D2', 'Device:LED', 'Red', 'LED_SMD:LED_0603_1608Metric', 'C2286', 'KT-0603R')
add('L1', 'Device:L', '4.7uH', 'Inductor_SMD:L_APV_ANR4020', 'C602031', 'FHD4020S-4R7MT')
# plugs and switches
add('J1', 'FC:Battery_XT30', 'XT30PW-M', 'Connector_AMASS:AMASS_XT30PW-M_1x02_P2.50mm_Horizontal', 'C431092', 'XT30PW-M')
add('J2', 'FC:TC2030', 'TC2030-NL', 'Connector:Tag-Connect_TC2030-IDC-NL_2x03_P1.27mm_Vertical', bom=False)
for r, v in (('J3', 'Steer 1'), ('J4', 'Steer 2'), ('J5', 'Claw left'), ('J6', 'Claw right')):
    add(r, 'FC:Servo_plug', v, 'Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical', 'C2937625', 'PZ254V-11-03P')
add('J7', 'FC:Igniter_terminal', 'KF350-3.5-2P', 'FC:KF350-3.5-2P', 'C474892', 'KF350-3.5-2P')
add('J8', 'FC:USB_C', 'TYPE-C-31-M-12', 'Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12', 'C165948', 'TYPE-C-31-M-12')
add('SW1', 'FC:Arming_switch', 'D2F-L3', 'FC:Omron_D2F-L3', 'C469124', 'D2F-L3')
add('SW2', 'Switch:SW_Push', 'BOOT', 'Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A', 'C318884', 'TS-1187A-B-A-B')
add('BZ1', 'FC:Buzzer', 'MLT-5030', 'FC:MLT-5030', 'C95297', 'MLT-5030')
add('H1 H2 H3', 'Mechanical:MountingHole', 'M2', 'MountingHole:MountingHole_2.2mm_M2', bom=False)
# capacitors
add('C2 C4 C7 C8 C9 C10 C11 C12 C13 C18 C19 C20 C21 C22 C23 C25 C27 C28 C29 C31 C32 C36', 'Device:C', '100n', C4, 'C307331', 'CL05B104KB54PNC')
add('C3', 'Device:C', '33n', C4, 'C106862', 'CC0402KRX7R9BB333')
add('C14 C16 C17 C34', 'Device:C', '2.2u', C4, 'C12530', 'CL05A225MQ5NSNC')
add('C1 C15 C24 C30 C35', 'Device:C', '10u', C8, 'C15850', 'CL21A106KAYNNNE')
add('C5 C6 C33', 'Device:C', '22u', C8, 'C45783', 'CL21A226MAQNNNE')
add('C26', 'Device:C_Polarized', '220u 16V', 'Capacitor_SMD:CP_Elec_6.3x7.7', 'C2887273', 'RVT220UF16V67RV0015')
# resistors
add('R1', 'Device:R', '51k', R4, 'C25794', '0402WGF5102TCE')
add('R2 R5 R7 R8 R13 R14 R15 R16 R18 R19 R20 R4 R22 R25 R28 R30', 'Device:R', '10k', R4, 'C25744', '0402WGF1002TCE')
add('R3 R21 R24 R29', 'Device:R', '22k', R4, 'C25768', '0402WGF2202TCE')
add('R6', 'Device:R', '1k', R4, 'C11702', '0402WGF1001TCE')
add('R9 R10 R11 R12', 'Device:R', '100', R4, 'C25076', '0402WGF1000TCE')
add('R17', 'Device:R', '1 ohm 2W', 'Resistor_SMD:R_2512_6332Metric', 'C2941595', 'RMH25FE1R00')
add('R23 R31', 'Device:R', '100k', R4, 'C25741', '0402WGF1003TCE')
add('R26 R27', 'Device:R', '5.1k', R4, 'C25905', '0402WGF5101TCE')
