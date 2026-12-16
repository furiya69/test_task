def pars_gpgga(line):
    if not line.startswith("$GPGGA,"):
        return None
    parts = line.split(",")
    if len(parts) < 8:
        return None
    if parts[6] in ("", "0"):
        return None
    if not parts[2] or not parts[3] or not parts[4] or not parts[5] or not parts[7]:
        return None

    try:
        lat = int(parts[2][:2]) + float(parts[2][2:]) / 60
        lon = int(parts[4][:3]) + float(parts[4][3:]) / 60
        sats = int(parts[7])
    except ValueError:
        return None

    return f"GPS: {lat:.4f}° {parts[3]}, {lon:.4f}° {parts[5]} | Супутники: {sats}"


if __name__ == "__main__":
    test_line = "$GPGGA,123519.487,4807.038,N,01131.000,E,1,08,0.9,545.4,M,46.9,M,,*42"
    print(pars_gpgga(test_line))
