import click


@click.group(context_settings={'help_option_names': ['-h', '--help']})
def cli():
    """Умный менеджер задач"""
    pass


@cli.command()
def hello():
    """Показать приветствие"""
    click.echo("Привет от Smart Task CLI!")


@cli.command()
def list():
    """Показать все задачи."""
    # Здесь будет вызов storage.get_all_tasks()
    click.echo('Список всех задач (заглушка)')


@cli.command()
@click.argument('title')
@click.option('--description', '-d', default='', help='Описание задачи')
def add(title, description):
    """Добавить новую задачу."""
    # Здесь будет вызов storage.add_tasks(...)
    click.echo(f'Добавлена задача {title} (заглушка)')


if __name__ == '__main__':
    cli()