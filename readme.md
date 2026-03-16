> [!WARNING]
> this tool was made largely with ai because its just a personal script for me, but i thought id upload it anyways

all this tool does it go through your movies and checks if there is a release with a higher custom score
than your current one. this is useful in setups where you say, want to prefer certain release groups
like CINEPHILES or WILDCAT over others. it can also be useful for things like prioritising things like criteron releases of movies,
certain audio formats, or whatever you want really.

it will output the results to results.txt

[trash guides](https://trash-guides.info/Radarr/Radarr-collection-of-custom-formats/) provides a collection of custom formats for radarr

## installation

- clone the repo somewhere locally

- move .env.example to .env and change its contents

> [!NOTE]
> `MAX_SCORE` means skip anything equal or above to this custom score
>
> `CHECK_DELAY` will add a delay in seconds between asking radarr to search movies. keep this to something like 30-60 to not spam your trackers

- start a python virtual environment to install the dependencies (linux only, no idea how you do this on windows, i dont use it)
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

- then just `python3 check.py` and it should start working
