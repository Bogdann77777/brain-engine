# Brain Engine

A powerful engine for managing workflows and models.

## Features
- **Workflow Management**: Define and execute workflows with Temporal.
- **Model Integration**: Support for multiple AI models.
- **Quality Validation**: Configurable validation rules for each stage.

## Quick Start

1. Clone the repository:
   ```bash
   git clone https://github.com/your-repo/brain-engine.git
   ```

2. Install dependencies:
   ```bash
   make install
   ```

3. Start the development environment:
   ```bash
   make up
   make dev
   ```

## Configuration

- `.env.example`: Copy to `.env` and fill in the required values.
- `config/`: Contains model definitions, workflow stages, and validation rules.

## Development

- Run tests:
  ```bash
  make test
  ```

- Lint and check types:
  ```bash
  make lint
  ```

- Security checks:
  ```bash
  make sec
  ```

## License

MIT