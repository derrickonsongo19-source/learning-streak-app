#!/usr/bin/env python3
import gi
gi.require_version('Gtk', '3.0')
gi.require_version('AppIndicator3', '0.1')
from gi.repository import Gtk, GLib, Gio, AppIndicator3
import os
import json
import datetime
import sys
from pathlib import Path
import subprocess

class StreakTracker:
    def __init__(self):
        self.streak_file = os.path.expanduser("~/.learning_streak.json")
        self.load_streak_data()
        self.create_indicator()
        
    def load_streak_data(self):
        default_data = {
            "current_streak": 0,
            "max_streak": 0,
            "last_updated": None,
            "last_missed": None,
            "grace_used": False
        }
        
        try:
            if os.path.exists(self.streak_file):
                with open(self.streak_file, 'r') as f:
                    self.data = json.load(f)
                self.check_streak_status()
            else:
                self.data = default_data
                self.save_streak_data()
        except:
            self.data = default_data
            
    def check_streak_status(self):
        if not self.data["last_updated"]:
            return
            
        try:
            last_date = datetime.datetime.fromisoformat(self.data["last_updated"])
            today = datetime.datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
            last_updated_date = last_date.replace(hour=0, minute=0, second=0, microsecond=0)
            
            days_diff = (today - last_updated_date).days
            
            if days_diff == 0:
                return
            elif days_diff == 1:
                if not self.data["grace_used"]:
                    self.data["grace_used"] = True
                    self.data["last_missed"] = today.isoformat()
                    self.save_streak_data()
                else:
                    self.break_streak()
            elif days_diff >= 2:
                self.break_streak()
        except:
            pass
        
    def break_streak(self):
        self.data["current_streak"] = 0
        self.data["grace_used"] = False
        self.data["last_missed"] = None
        self.save_streak_data()
        
    def update_streak(self):
        today = datetime.datetime.now()
        last_date = None
        
        if self.data["last_updated"]:
            last_date = datetime.datetime.fromisoformat(self.data["last_updated"])
            last_date = last_date.replace(hour=0, minute=0, second=0, microsecond=0)
        
        today_date = today.replace(hour=0, minute=0, second=0, microsecond=0)
        
        if last_date == today_date and self.data["current_streak"] > 0:
            self.show_notification("Already Updated", "You already updated today!")
            return True
            
        if self.data["grace_used"] and self.data["last_missed"]:
            missed_date = datetime.datetime.fromisoformat(self.data["last_missed"])
            missed_date = missed_date.replace(hour=0, minute=0, second=0, microsecond=0)
            
            if missed_date == today_date:
                self.data["grace_used"] = False
                self.data["last_missed"] = None
            else:
                self.data["current_streak"] += 1
        else:
            self.data["current_streak"] += 1
            
        if self.data["current_streak"] > self.data["max_streak"]:
            self.data["max_streak"] = self.data["current_streak"]
            
        self.data["last_updated"] = today.isoformat()
        self.save_streak_data()
        
        self.show_notification("Streak Updated!", f"Current streak: {self.data['current_streak']} days")
        return True
        
    def save_streak_data(self):
        with open(self.streak_file, 'w') as f:
            json.dump(self.data, f, indent=2)
            
    def create_indicator(self):
        self.menu = Gtk.Menu()
        
        update_item = Gtk.MenuItem(label="Update Today's Streak")
        update_item.connect("activate", lambda x: self.update_streak())
        self.menu.append(update_item)
        
        stats_item = Gtk.MenuItem(label="View Statistics")
        stats_item.connect("activate", lambda x: self.show_stats())
        self.menu.append(stats_item)
        
        self.menu.append(Gtk.SeparatorMenuItem())
        
        reset_item = Gtk.MenuItem(label="Reset Streak")
        reset_item.connect("activate", lambda x: self.reset_streak())
        self.menu.append(reset_item)
        
        self.menu.append(Gtk.SeparatorMenuItem())
        
        quit_item = Gtk.MenuItem(label="Quit")
        quit_item.connect("activate", lambda x: Gtk.main_quit())
        self.menu.append(quit_item)
        
        self.menu.show_all()
        
        self.indicator = AppIndicator3.Indicator.new(
            "streak-tracker",
            "dialog-information",
            AppIndicator3.IndicatorCategory.APPLICATION_STATUS
        )
        self.indicator.set_status(AppIndicator3.IndicatorStatus.ACTIVE)
        self.indicator.set_menu(self.menu)
        self.indicator.set_title(f"Streak: {self.data['current_streak']} days")
        
    def show_stats(self):
        dialog = Gtk.MessageDialog(
            transient_for=None,
            flags=0,
            message_type=Gtk.MessageType.INFO,
            buttons=Gtk.ButtonsType.OK,
            text=f"Current Streak: {self.data['current_streak']} days\nMax Streak: {self.data['max_streak']} days"
        )
        dialog.run()
        dialog.destroy()
        
    def reset_streak(self):
        dialog = Gtk.MessageDialog(
            transient_for=None,
            flags=0,
            message_type=Gtk.MessageType.WARNING,
            buttons=Gtk.ButtonsType.YES_NO,
            text="Reset streak to 0?"
        )
        response = dialog.run()
        if response == Gtk.ResponseType.YES:
            self.data["current_streak"] = 0
            self.data["grace_used"] = False
            self.data["last_missed"] = None
            self.save_streak_data()
            self.indicator.set_title(f"Streak: {self.data['current_streak']} days")
            self.show_notification("Reset", "Streak reset to 0")
        dialog.destroy()
        
    def show_notification(self, title, message):
        try:
            subprocess.run(['notify-send', title, message])
        except:
            pass

def main():
    app = StreakTracker()
    Gtk.main()

if __name__ == "__main__":
    main()
