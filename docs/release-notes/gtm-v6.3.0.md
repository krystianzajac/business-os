# Universal GTM playbook v6.3.0

The growth track is a small script that asks you plain questions, checks the answers and keeps your list of who to contact next. This version makes your yes last, and asks only where something really changed. It builds on 6.2.0.

## What is new
- **Yes to a waiting line:** when a line waits because an earlier value changed, `confirm QUESTION#ROW` keeps it as it stands. If the same value changes again, it asks again. Confirming the step does the same.
- **One change, every audience:** a business-wide answer changed from one audience holds only the lines that carry the old value, in every audience.
- **Caps and left-out lines:** when channel caps are over your total only with a line that is left out, you are told.
- **Fixes:** a rule this version does not know holds its step; a new order of rows no longer ends a waiver; a changed value no longer keeps the evidence of the old one.

**What you have to do:** nothing. An answers file of 6.2.0 opens as it is. Once this version has written to it after a yes to a waiting line, 6.2.0 no longer reads it.

Coming from 6.1.0 or 6.0.0, run `track.py upgrade OLD-FILE NEW-FILE` first. `upgrade` puts decisions you neither gave nor confirmed up for your yes or no.
