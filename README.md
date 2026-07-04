# Phone Tracking App (No Serial Numbers)

This project is a small proof-of-concept tracker that uses a friendly alias and phone number to identify a device instead of relying on a hardware serial number.

## Features
- Register a phone with an alias and phone number
- Update its location with coordinates
- View the location history for a phone

## Example usage

Register a phone:"+25657342199"

```bash
python app.py register --alias "Alice Phone" --phone "+15551234567"
```

Update location:"kampala"

```bash
python app.py update --phone "+256577342199
" --lat 40.7128 --lon -74.006 --note "Office"
```

List all phones:
```bash
python app.py list
```

View location history:
```bash
python app.py history --phone "+25675734
2199"
```
