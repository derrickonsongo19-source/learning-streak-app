#!/bin/bash
echo "Installing Learning Streak Tracker..."

# Create application directory
APP_DIR="$HOME/.local/share/streak-tracker"
mkdir -p "$APP_DIR"

# Copy the main script
cp streak_tracker.py "$APP_DIR/"

# Make it executable
chmod +x "$APP_DIR/streak_tracker.py"

# Create desktop entry
DESKTOP_FILE="$HOME/.local/share/applications/streak-tracker.desktop"
cat > "$DESKTOP_FILE" <<EOF
[Desktop Entry]
Type=Application
Name=Learning Streak Tracker
Comment=Track your daily learning streak
Exec=python3 $APP_DIR/streak_tracker.py
Icon=$HOME/.local/share/icons/streak-tracker.svg
Categories=Utility;Education;
Terminal=false
StartupNotify=true
EOF

# Install dependencies
echo "Installing dependencies..."
sudo apt-get update
sudo apt-get install -y python3-gi python3-gi-cairo gir1.2-appindicator3-0.1
sudo apt-get install -y libcairo2-dev libgirepository1.0-dev

# Create launcher script
LAUNCHER="$HOME/.local/bin/streak-tracker"
mkdir -p "$HOME/.local/bin"
cat > "$LAUNCHER" <<EOF
#!/bin/bash
cd "$APP_DIR"
python3 streak_tracker.py
EOF
chmod +x "$LAUNCHER"

echo ""
echo "Installation complete!"
echo "The application will start automatically on login."
echo ""
echo "You can also start it manually by running:"
echo "  streak-tracker"
echo ""
echo "Look for the green icon in your system tray!"
