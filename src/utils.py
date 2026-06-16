import os
import boto3

def get_latest_file(base_folder, filename):
    """Works for both local paths and S3 paths."""
    
    if base_folder.startswith("s3://"):
        path = base_folder.replace("s3://", "")
        bucket = path.split("/")[0]
        prefix = "/".join(path.split("/")[1:])
        if not prefix.endswith("/"):
            prefix += "/"
        
        s3 = boto3.client("s3")
        response = s3.list_objects_v2(Bucket=bucket, Prefix=prefix, Delimiter="/")
        folders = [p["Prefix"] for p in response.get("CommonPrefixes", [])]
        folders.sort(reverse=True)
        latest_folder = folders[0]
        return f"s3://{bucket}/{latest_folder}{filename}"
    else:
        date_folders = os.listdir(base_folder)
        date_folders.sort(reverse=True)
        latest_folder = date_folders[0]
        return os.path.join(base_folder, latest_folder, filename)