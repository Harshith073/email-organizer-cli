# Example Email Files

This directory contains sample `.eml` files for testing the Email Organizer CLI.

## Sample Emails Included

1. **invoice_001.eml** - A billing invoice email
2. **meeting_reminder.eml** - A team meeting reminder
3. **welcome_newsletter.eml** - An HTML newsletter
4. **support_ticket.eml** - A support ticket confirmation
5. **duplicate_invoice.eml** - A duplicate of the invoice (for testing duplicate detection)
6. **project_update.eml** - A project status update

## Testing the Tool

Try these commands with the sample emails:

### Analyze the sample emails
```bash
python organize_emails.py analyze examples/sample_emails
```

### Organize by sender
```bash
python organize_emails.py organize examples/sample_emails --by sender
```

### Find duplicates
```bash
python organize_emails.py duplicates examples/sample_emails
```

### Filter by keyword
```bash
python organize_emails.py filter examples/sample_emails --keywords "invoice" "meeting"
```

### Generate statistics
```bash
python organize_emails.py stats examples/sample_emails
```
