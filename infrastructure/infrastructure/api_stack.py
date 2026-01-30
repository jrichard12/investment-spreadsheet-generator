from aws_cdk import (
    Stack,
    Duration,
    aws_lambda as _lambda,
    aws_apigatewayv2 as apigw,
    aws_apigatewayv2_integrations as integrations,
    aws_logs as logs,
    CfnOutput
)
from constructs import Construct


class ApiStack(Stack):
    def __init__(self, scope: Construct, id: str, **kwargs):
        super().__init__(scope, id, **kwargs)

        calculator_lambda = _lambda.DockerImageFunction(
            self,
            "CalculatorEngineLambda",
            code=_lambda.DockerImageCode.from_image_asset("../backend"),
            timeout=Duration.seconds(15),
            memory_size=128,
        )

        http_api = apigw.HttpApi(
            self,
            "CalculatorHttpApi",
            api_name="investment-api",
            default_integration=integrations.HttpLambdaIntegration(
                "LambdaIntegration",
                calculator_lambda,
            ),
            cors_preflight=apigw.CorsPreflightOptions(
                allow_origins=["*"],  # or a list of your frontend domains
                allow_methods=[apigw.CorsHttpMethod.GET, apigw.CorsHttpMethod.POST],
                allow_headers=["Content-Type", "Authorization"],
            ),
        )

        # Output the HTTP API endpoint
        CfnOutput(
            self,
            "ApiEndpoint",
            value=http_api.url,
            description="HTTP API URL for Investment Calculator",
        )
