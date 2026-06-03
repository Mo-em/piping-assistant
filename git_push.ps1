param(
	[string]$RemoteUrl = "https://github.com/Mo-em/EngineeringAI.git",
	[string]$CommitMessage = "First working version with UI; forwards prompts to OpenAI for responses"
)

Write-Host "Using remote: $RemoteUrl"

# Initialize repo if needed
if (-not (Test-Path -Path .git)) {
	Write-Host "No .git found - initializing repository"
	git init
}

# Ensure remote is set to the requested URL
$existingRemote = git remote get-url origin 2>$null
if ($LASTEXITCODE -ne 0) {
	Write-Host "Adding remote 'origin' -> $RemoteUrl"
	git remote add origin $RemoteUrl
} else {
	if ($existingRemote -ne $RemoteUrl) {
		Write-Host "Updating remote 'origin' to $RemoteUrl"
		git remote set-url origin $RemoteUrl
	} else {
		Write-Host "Remote 'origin' already set to $RemoteUrl"
	}
}

# Stage changes
git add .

# Only commit if there are staged changes
$status = git status --porcelain
if (-not [string]::IsNullOrEmpty($status)) {
	git commit -m "$CommitMessage"
} else {
	Write-Host "No changes to commit."
}

# Ensure branch is 'main' and push
git branch -M main
git push -u origin main

Write-Host "Push script finished. If the push failed, check credentials and remote permissions."