# Pec Controller

Control games using your pectoral muscles! Works with Crossy Road, Flappy Bird, or any game that uses arrow keys.

## Controls

| Flex      | Action       |
| --------- | ------------ |
| Left pec  | Move left    |
| Right pec | Move right   |
| Both pecs | Move forward |

## Usage

### 1. Calibrate First

Position the detection boxes over your pecs:

```bash
python main.py --calibrate
```

- **Drag boxes** to position them over your pecs
- **Drag corners** to resize
- **+/-** to adjust sensitivity threshold
- **S** to save and exit
- **Q** to quit without saving

### 2. Test in Debug Mode

Test detection without sending key presses:

```bash
python main.py --debug
```

Flex your pecs and watch the motion bars. Adjust calibration if needed.

### 3. Play

```bash
python main.py
```

Open your game, then flex to control it!

## Tips

- **Lighting**: Ensure good, consistent lighting on your chest
- **Camera position**: Point the camera directly at your chest
- **Clothing**: Works best with a fitted shirt or no shirt
- **Start with high threshold**: Lower it gradually if detection is too sensitive

## Troubleshooting

**Camera not found?**

```bash
python main.py --camera 1  # Try a different camera index
```

**Too sensitive / not sensitive enough?**

- Run calibration mode and adjust the threshold with +/-
- Higher threshold = less sensitive
- Lower threshold = more sensitive
