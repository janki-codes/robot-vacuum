# Decision log

## 01-Hardware selection
An iRobot Roomba 965 was selected as a representative hardware example, as this was familiar to the development team. 

## 02-Users
To match a realistic use case service technicians were selected over consumer device owners as the target user because logically they would be able to pull device logs from the hardware without additional guidance. Consumer users would require significantly more support to be able to provide logs to a tool. Additionally, as the first iteration of the tool it is sensible to target internal rather than external users. Consumer users could be targeted if the tool was developed as an additional component to a mobile/web app where logs would be sent to the tool automatically.

## 03-Use Case
A realistic use case for a service technician is to understand if any parts were faulty or behaving outside the expected criteria during the last run and if so to investigate (and potentially replace components) if needed. The output format will be a prioritised list of tasks to complete the service. 

Alternative use case: A service tech review logs if they needed to understand issues with configuration. This may require input sourced from a user about their configuration and therefore would be more complex to implement in the time constraints. 

## 04-Tool format
Due to time constraints a CLI tool will be developed rather than a web interface or API. A web interface would be ideal for ease of use and an API would enable active rather than reactive problem solving however both would take more time to implement. 

## 05-Frameworks
For the purpose of initial tool development, Python will be used due to it's development speed, familiarity to the development team and simplicity in creating a CLI. 

## 06-Simplifications for the event model 
- The system cannot resume post "Fault" state. 
- Spot cleaning button is out of scope
- The system does not resume cleaning after returning to full charge, if a low battery stopped a cleaning session

## 07-Log Schema Format 
JSON over CSV schema to enable variation within fields 

## 08-Telemetry frequency
The frequency of telemetry events was reduced for the purpose of generating example logs, though would be higher in practice
