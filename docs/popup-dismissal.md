# Popup dismissal

`PopupDismissController` polls the Windows cursor every 80 ms while a recognized word is displayed. It hides the popup when the cursor leaves that word's half-open screen rectangle. Dismissal stops only the popup monitor; it does not stop the application, so the runtime can display the next recognized word.
