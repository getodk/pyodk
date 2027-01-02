# Examples

Examples of solutions to different types of problems.

Please help us expand this resource! Contribute an example by [opening a pull request](https://github.com/getodk/pyodk/pulls). You can also share what you've done or what you'd like to see in [an issue](https://github.com/getodk/pyodk/issues).


## Notebooks

[Using `pyodk` and `pandas` for basic analysis](notebooks/basic-analysis-pandas.ipynb)

A standalone Jupyter notebook intended to introduce `pyodk` and show how it can be used with `pandas` and `geopandas` to perform basic analysis. Shows building a client and fetching data for a form. You can try this on your server using [this form definition](notebooks/fav_color.xlsx).

[Going beyond `pyodk`'s library methods](notebooks/beyond-library-methods.ipynb)

A standalone Jupyter notebook that shows how the raw HTTP method access and the [API docs](https://docs.getodk.org/central-api) can be used together to make use of the full ODK Central API.

[Working with repeats](notebooks/working-with-repeats.ipynb)

A Jupyter notebook demonstrating some options for working with repeats.

[October 2022 webinar materials](notebooks/2022-10-pyodk-webinar.ipynb)

A Jupyter notebook companion to an October 2022 webinar by Hélène Martin introducing `pyodk`. Includes link to the session recording.


## Scripts

[App User provisioning script](app_user_provisioner/app_user_provisioner.py)

A script that reads names from a CSV and creates an App User for each one that isn't currently used by an active App User on the server. Also creates customized QR codes for each new App User.

[Create Entities from CSV data](create_entities_from_submissions/create_entities_from_submissions.py)

A script that reads data from a CSV and creates Entities.

[Mail merge script](mail_merge/mail_merge.py)

A script that uses mail merge to create personalized Word documents with data from Central.

[Create or Update Form script](create_or_update_form/create_or_update_form.py)

A script to create or update a form, optionally with attachments.

[Print approved submissions with repeats](repeat_report/repeat_report.py)

Try the [sample data](repeat_report/case.json) before connecting to Central.
From `docs/examples/repeat_report`, run `python repeat_report.py sample.html`
and open the file in a browser. Print or save as PDF. A1 should have nine
birds and zero frogs. A2 was rejected. A3 starts a new page with no
observations. The script uses the same [form](notebooks/simple_repeat.xlsx)
as the repeats notebook.
