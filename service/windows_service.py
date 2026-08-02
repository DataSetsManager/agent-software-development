import servicemanager
import win32event
import win32service
import win32serviceutil
from dsm_development_agent.worker import run_once

class DevelopmentAgentService(win32serviceutil.ServiceFramework):
    _svc_name_="DataSetsManagerDevelopmentAgent"; _svc_display_name_="DataSetsManager Software Development Agent"
    def __init__(self,args): super().__init__(args); self.stop_event=win32event.CreateEvent(None,0,0,None)
    def SvcStop(self): self.ReportServiceStatus(win32service.SERVICE_STOP_PENDING); win32event.SetEvent(self.stop_event)
    def SvcDoRun(self):
        servicemanager.LogInfoMsg("Development Agent pilot service started")
        if win32event.WaitForSingleObject(self.stop_event,1000)==win32event.WAIT_TIMEOUT: run_once()
if __name__=="__main__": win32serviceutil.HandleCommandLine(DevelopmentAgentService)
