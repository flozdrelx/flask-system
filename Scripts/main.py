from app import create_app

app = create_app()

if __name__ == '__main__':
    try:
        app.run(debug=True)
    except KeyboardInterrupt:
        print('Application stopped by user.')
    except Exception as e:
        print(f'An error occurred: {e}')