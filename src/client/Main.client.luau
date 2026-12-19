local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local UserInputService = game:GetService("UserInputService")

local player = Players.LocalPlayer
local remotes = ReplicatedStorage:WaitForChild("Remotes")
local stateRemote = remotes:WaitForChild("State")
local actionRemote = remotes:WaitForChild("Action")

local state = {
	cash = 500,
	wanted = 0,
	missionComplete = false,
}

local playerGui = player:WaitForChild("PlayerGui")
local screenGui = Instance.new("ScreenGui")
screenGui.Name = "MidnightHUD"
screenGui.ResetOnSpawn = false
screenGui.Parent = playerGui

local function styleLabel(name, position, size, textColor)
	local label = Instance.new("TextLabel")
	label.Name = name
	label.Position = position
	label.Size = size
	label.BackgroundColor3 = Color3.fromRGB(12, 14, 20)
	label.BackgroundTransparency = 0.25
	label.BorderSizePixel = 0
	label.Font = Enum.Font.GothamBold
	label.TextColor3 = textColor
	label.TextSize = 20
	label.Parent = screenGui
	return label
end

local cashLabel = styleLabel("Cash", UDim2.fromOffset(24, 24), UDim2.fromOffset(170, 44), Color3.fromRGB(95, 255, 145))
cashLabel.Text = "$500"

local wantedLabel = styleLabel("Wanted", UDim2.fromOffset(24, 76), UDim2.fromOffset(170, 44), Color3.fromRGB(255, 90, 90))
wantedLabel.Text = "★☆☆☆☆"

local missionLabel = styleLabel("Mission", UDim2.new(0.5, -220, 1, -92), UDim2.fromOffset(440, 68), Color3.fromRGB(255, 210, 100))
missionLabel.Text = "Reach the golden marker"

local helpLabel = styleLabel("Help", UDim2.new(1, -254, 1, -92), UDim2.fromOffset(230, 68), Color3.fromRGB(220, 220, 220))
helpLabel.TextSize = 16
helpLabel.Text = "E - Vehicle / Mission\nX - Report crime"

local function updateHud()
	cashLabel.Text = "$" .. tostring(state.cash)
	wantedLabel.Text = string.rep("★", state.wanted) .. string.rep("☆", 5 - state.wanted)
	if state.missionComplete then
		missionLabel.Text = "Mission complete — $750 earned"
		helpLabel.Text = "Explore the city\nCars use the vehicle seat"
	else
		missionLabel.Text = "Reach the golden marker"
	end
end

stateRemote.OnClientEvent:Connect(function(newState)
	state = newState
	updateHud()
end)

UserInputService.InputBegan:Connect(function(input, processed)
	if processed then
		return
	end
	if input.KeyCode == Enum.KeyCode.X then
		actionRemote:FireServer("Crime")
	elseif input.KeyCode == Enum.KeyCode.E then
		actionRemote:FireServer("EnterMission")
	end
end)

updateHud()
