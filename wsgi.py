from importlib.util import spec_from_file_location, module_from_spec
from pathlib import Path

app_file = Path(__file__).with_name("app.py")
spec = spec_from_file_location("travel_app_entry", app_file)
module = module_from_spec(spec)
spec.loader.exec_module(module)

app = module.app
