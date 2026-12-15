name: Continuous Deployment

# Allow manual deployment testing
on:
  workflow_dispatch:

permissions:
  contents: read

concurrency:
  group: pokestorage-deployment
  cancel-in-progress: false

jobs:
  deploy:
    name: Deploy Application
    runs-on: ubuntu-latest

    if: github.ref == 'refs/heads/main'

    env:
      EC2_INSTANCE_ID: ${{ vars.EC2_INSTANCE_ID }}

    steps:
      - name: Checkout repository
        uses: actions/checkout@v7

      # Configure Python for deployment scripts
      - name: Setup Python
        uses: actions/setup-python@v7
        with:
          python-version: "3.12"

      - name: Install AWS SDK
        run: python -m pip install boto3

      # Authenticate using AWS Academy credentials
      - name: Configure AWS credentials
        uses: aws-actions/configure-aws-credentials@v6.3.2
        with:
          aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
          aws-secret-access-key: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
          aws-session-token: ${{ secrets.AWS_SESSION_TOKEN }}
          aws-region: us-east-1

      # Verify remote communication with EC2
      - name: Test EC2 connection
        run: python scripts/deploy.py
