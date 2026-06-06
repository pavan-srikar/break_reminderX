# break_reminderX

I made this break reminder script thing that runs on startup and interrupts your screen every 30 minutes with a random epic quote written by me. Built with PyQt6 for native KDE Wayland support. Drop your quotes in quotes.txt and forget about it.

### images

![main iamge](images/image1.png)
![main iamge](images/one%20day%20you%20will%20miss.png)
![main iamge](images/the%20algorithm%20profits.png)

### How to add this to startup

```
bashnano ~/.config/autostart/break_reminder.desktop
```

paste this: (after changing the path)
```
[Desktop Entry]
Type=Application
Name=Break Reminder
Exec=bash -c "sleep 10 && /usr/bin/python3 /home/pavan/Hack_Stuff/break_reminderX/reminder.py"
Hidden=false
X-KDE-autostart-enabled=true

```

replace the path with your actual script path, save, done.
verify your path real quick:

```
bashwhich python  # make sure it's the right python
realpath break_reminder.py  # get full path
```

log out and back in to test
