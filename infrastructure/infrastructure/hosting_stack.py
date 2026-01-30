from aws_cdk import (
    Stack,
    RemovalPolicy,
    CfnOutput,
)
from constructs import Construct
from aws_cdk import aws_s3 as s3
from aws_cdk import aws_cloudfront as cloudfront
from aws_cdk import aws_cloudfront_origins as origins
from aws_cdk import aws_s3_deployment as s3deploy


class HostingStack(Stack):
    def __init__(self, scope: Construct, id: str, **kwargs):
        super().__init__(scope, id, **kwargs)

        # --------------------
        # S3 Bucket (private)
        # --------------------
        site_bucket = s3.Bucket(
            self,
            "InvestmentToolHostingBucket",
            block_public_access=s3.BlockPublicAccess.BLOCK_ALL,
            encryption=s3.BucketEncryption.S3_MANAGED,
            removal_policy=RemovalPolicy.DESTROY,  # prototype only
            auto_delete_objects=True,               # prototype only
        )

        # ----------------------------------
        # Response headers policy (iframe-safe)
        # ----------------------------------
        response_headers_policy = cloudfront.ResponseHeadersPolicy(
            self,
            "EmbedFriendlyHeaders",
            security_headers_behavior=cloudfront.ResponseSecurityHeadersBehavior(
                content_security_policy=cloudfront.ResponseHeadersContentSecurityPolicy(
                    content_security_policy="frame-ancestors *",
                    override=True,
                ),
                referrer_policy=cloudfront.ResponseHeadersReferrerPolicy(
                    referrer_policy=cloudfront.HeadersReferrerPolicy.NO_REFERRER,
                    override=True,
                ),
                content_type_options=cloudfront.ResponseHeadersContentTypeOptions(
                    override=True
                ),
                xss_protection=cloudfront.ResponseHeadersXSSProtection(
                    protection=True,
                    mode_block=True,
                    override=True,
                ),
                # IMPORTANT: no X-Frame-Options
            ),
        )

        # --------------------
        # CloudFront Distribution
        # --------------------
        distribution = cloudfront.Distribution(
            self,
            "InvestmentToolDistribution",
            default_root_object="index.html",
            default_behavior=cloudfront.BehaviorOptions(
                origin=origins.S3Origin(site_bucket),
                viewer_protocol_policy=cloudfront.ViewerProtocolPolicy.REDIRECT_TO_HTTPS,
                response_headers_policy=response_headers_policy,
            ),
        )

        # --------------------
        # Deploy frontend build
        # --------------------
        s3deploy.BucketDeployment(
            self,
            "DeployInvestmentTool",
            sources=[
                # Vite
                s3deploy.Source.asset("../frontend/dist"),

                # CRA (use instead if needed)
                # s3deploy.Source.asset("../frontend/build"),
            ],
            destination_bucket=site_bucket,
            distribution=distribution,
            distribution_paths=["/*"],
        )

        # --------------------
        # Output CloudFront URL
        # --------------------
        CfnOutput(
            self,
            "InvestmentToolUrl",
            value=f"https://{distribution.domain_name}",
        )
       
