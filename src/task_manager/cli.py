import click


@click.group(context_settings={'help_option_names': ['-h', '--help']})
def cli():
    """Умный менеджер задач"""
    pass


@cli.command()
def hello():
    """Показать приветствие"""
    click.echo("Привет от Smart Task CLI!")


if __name__ == '__main__':
    cli()