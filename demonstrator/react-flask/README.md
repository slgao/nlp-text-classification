# Demonstrator powered by React and Flask

![Demo](./images/demo.png)

### Setup

Follow the instructions for client and server setup and later navigate
to [http://localhost:4000/](http://localhost:4000/) to use the app.

#### Client
1. Install `npm` and `yarn`
1. Navigate to client - `$ cd client`
1. Install the client dependencies by executing `$ yarn install`
1. Build the client with `$ yarn build`

#### Server
   
1. Install the anaconda environment in ./server `$ conda env create -f environment.yml`
1. Install the german spacy model with `(nep-demonstrator) $ python -m spacy download de_core_news_md`
1. Start the server with `(nep-demonstrator) $ python main.py`
1. Shut down the server with  `(nep-demonstrator) $ python shut_down_server.py`
