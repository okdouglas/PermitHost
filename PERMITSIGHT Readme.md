PERMITSIGHT Readme



Do not change file path directories. Will cause crashing. This Folder contains multiple programs.PermitSight is the mapping function, while PermitLogic is the CRM to manage data. 



PermitSight uses all dependencies from the main folder and exports new reports into the midconsight\_permitted main folder. PermitLogic should only be run after ITD files have been updated.



Notes: 

12/5 Both the applications are working. 29 leads total, 10 new in the last 7 days. Since this is the first update with the CRM working, need to create note files for future updates. PermitLogic needs heavy work:



* Data Import from Processed\_Leads needs to be automated into the import\_leads.py script



* Companies are not currently clickable from inside the PermitLogic application. Need to have the database updated for the ability to click into operators, create contacts, create deals and have a fully functioning application. This would be processed as an update to the PermitLogicv1.0.txt file that is referenced by import\_leads.py. 



* PermitLogic Dashboard needs updates too. "New This Week" should pull information from "This\_Weeks\_Leads". Since "This\_Weeks\_Leads" is an exported file from running "import\_leads.py" in PermitSight, we have to double check that the date columns are also being properly referenced. Two known bugs PermitLogic>Leads>LastPermit and PermitSight>Map View> Well Permit Icon click> Permit Date NA and also referencing Date: .



* Eventually we want to host the map view from within the PermitLogic application as an additional module. The location logic on this might be busted because of nested file folders. will need to run comprehensive check to do this, make backups. 







PermitSight Workflow:



open MidconSight\_permitted

move ITD-wells-formations-daily in Permits\_History to Archived Data

download new ITD file

rename to ITD-wells-formations-daily and put in Permits\_history



open terminal

cd MidconSight\_permitted

run python PermitSight.py





OCC "Intent To Drill- Last 7 Days" : https://oklahoma.gov/occ/divisions/oil-gas/oil-gas-data.html



PermitLogic Workflow:

only run after PermitSight ITD has been updated, will cause breakage



open terminal 

cd C:\\Users\\plopt\\OneDrive\\Desktop\\midconsight\_permitted\\PermitLogic\\Setup

run python import\_leads.py



open PermitLogic.html

upload csv (Processed\_Leads) - working to get this automatically updated









