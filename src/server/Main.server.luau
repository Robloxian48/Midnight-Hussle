local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Config = require(ReplicatedStorage.Shared.Config)

local remotes = Instance.new("Folder")
remotes.Name = "Remotes"
remotes.Parent = ReplicatedStorage

local stateRemote = Instance.new("RemoteEvent")
stateRemote.Name = "State"
stateRemote.Parent = remotes

local actionRemote = Instance.new("RemoteEvent")
actionRemote.Name = "Action"
actionRemote.Parent = remotes

local policeFolder = workspace:FindFirstChild("Police") or Instance.new("Folder")
policeFolder.Name = "Police"
policeFolder.Parent = workspace

local worldFolder = workspace:FindFirstChild("MidnightCity") or Instance.new("Folder")
worldFolder.Name = "MidnightCity"
worldFolder.Parent = workspace

local playerStates = {}

local function createPart(parent, name, size, position, color, canCollide)
	local part = Instance.new("Part")
	part.Name = name
	part.Size = size
	part.Position = position
	part.Color = color
	part.Anchored = true
	part.TopSurface = Enum.SurfaceType.Smooth
	part.BottomSurface = Enum.SurfaceType.Smooth
	part.CanCollide = canCollide ~= false
	part.Parent = parent
	return part
end

local function buildWorld()
	createPart(worldFolder, "Ground", Vector3.new(Config.WorldSize, 2, Config.WorldSize), Vector3.new(0, -1, 0), Color3.fromRGB(42, 70, 42))

	local roadPositions = {-300, -150, 0, 150, 300}
	for _, offset in roadPositions do
		createPart(worldFolder, "RoadZ", Vector3.new(34, 0.2, Config.WorldSize), Vector3.new(offset, 0.15, 0), Color3.fromRGB(56, 58, 62))
		createPart(worldFolder, "RoadX", Vector3.new(Config.WorldSize, 0.2, 34), Vector3.new(0, 0.15, offset), Color3.fromRGB(56, 58, 62))
	end

	for blockX = -375, 375, 150 do
		for blockZ = -375, 375, 150 do
			if math.abs(blockX) % 300 == 0 and math.abs(blockZ) % 300 == 0 then
				continue
			end
			local height = 30 + math.random(20, 95)
			createPart(
				worldFolder,
				"Building",
				Vector3.new(78, height, 78),
				Vector3.new(blockX, height / 2 + 0.2, blockZ),
				Color3.fromRGB(math.random(58, 95), math.random(58, 95), math.random(62, 100))
			)
		end
	end

	local wallHeight = 8
	createPart(worldFolder, "NorthBarrier", Vector3.new(Config.WorldSize, wallHeight, 2), Vector3.new(0, wallHeight / 2, -Config.WorldSize / 2), Color3.fromRGB(30, 30, 35))
	createPart(worldFolder, "SouthBarrier", Vector3.new(Config.WorldSize, wallHeight, 2), Vector3.new(0, wallHeight / 2, Config.WorldSize / 2), Color3.fromRGB(30, 30, 35))
	createPart(worldFolder, "WestBarrier", Vector3.new(2, wallHeight, Config.WorldSize), Vector3.new(-Config.WorldSize / 2, wallHeight / 2, 0), Color3.fromRGB(30, 30, 35))
	createPart(worldFolder, "EastBarrier", Vector3.new(2, wallHeight, Config.WorldSize), Vector3.new(Config.WorldSize / 2, wallHeight / 2, 0), Color3.fromRGB(30, 30, 35))

	local lighting = game:GetService("Lighting")
	lighting.ClockTime = 21
	lighting.Brightness = 1.5
	lighting.Ambient = Color3.fromRGB(55, 65, 90)
	lighting.OutdoorAmbient = Color3.fromRGB(40, 50, 75)
	lighting.FogColor = Color3.fromRGB(20, 25, 35)
	lighting.FogEnd = 650
end

local function makeVehicle(name, position, color)
	local vehicle = createPart(worldFolder, name, Vector3.new(8, 2.5, 14), position, color, true)
	vehicle.Anchored = false
	vehicle.CustomPhysicalProperties = PhysicalProperties.new(2, 0.25, 0.25)

	local seat = Instance.new("VehicleSeat")
	seat.Name = "DriverSeat"
	seat.Size = Vector3.new(4, 1, 5)
	seat.Position = vehicle.Position + Vector3.new(0, 1.7, -1)
	seat.Anchored = false
	seat.Parent = vehicle

	local seatWeld = Instance.new("WeldConstraint")
	seatWeld.Part0 = vehicle
	seatWeld.Part1 = seat
	seatWeld.Parent = seat

	local wing = createPart(vehicle, "Roof", Vector3.new(6, 1.5, 7), vehicle.Position + Vector3.new(0, 2.1, -0.5), Color3.fromRGB(35, 38, 42), true)
	wing.Anchored = false
	local roofWeld = Instance.new("WeldConstraint")
	roofWeld.Part0 = vehicle
	roofWeld.Part1 = wing
	roofWeld.Parent = wing
	return vehicle
end

buildWorld()

local spawnLocation = Instance.new("SpawnLocation")
spawnLocation.Name = "CitySpawn"
spawnLocation.Size = Vector3.new(12, 1, 12)
spawnLocation.Position = Config.SpawnPosition
spawnLocation.Anchored = true
spawnLocation.Neutral = true
spawnLocation.Transparency = 0.6
spawnLocation.Color = Color3.fromRGB(80, 110, 180)
spawnLocation.Parent = worldFolder

local vehicleSpawns = {
	Vector3.new(-300, 4, -80), Vector3.new(0, 4, 80),
	Vector3.new(300, 4, -230), Vector3.new(-150, 4, 150),
	Vector3.new(150, 4, 300),
}
for index, position in vehicleSpawns do
	makeVehicle("Cruiser-" .. index, position, if index % 2 == 0 then Color3.fromRGB(25, 55, 105) else Color3.fromRGB(130, 35, 35))
end

local missionMarker = Instance.new("Part")
missionMarker.Name = "MissionMarker"
missionMarker.Size = Vector3.new(10, 1, 10)
missionMarker.Position = Vector3.new(-300, 1, -300)
missionMarker.Shape = Enum.PartType.Cylinder
missionMarker.Color = Color3.fromRGB(255, 180, 45)
missionMarker.Material = Enum.Material.Neon
missionMarker.Anchored = true
missionMarker.CanCollide = false
missionMarker.Parent = worldFolder

missionMarker.Rotation = Vector3.new(0, 0, 90)

local missionActive = true

local function sendState(player)
	local state = playerStates[player]
	if state then
		stateRemote:FireClient(player, state)
	end
end

local function addHeat(player, amount)
	local state = playerStates[player]
	if not state then
		return
	end
	state.wanted = math.min(Config.MaxWantedLevel, state.wanted + amount)
	state.wantedUntil = os.clock() + 25
	sendState(player)
end

local function makePolice(player)
	local character = player.Character
	if not character then
		return
	end

	local root = character:FindFirstChild("HumanoidRootPart")
	if not root then
		return
	end

	local npc = Instance.new("Model")
	npc.Name = "PoliceOfficer"
	npc:SetAttribute("TargetUserId", player.UserId)
	npc.Parent = policeFolder

	local torso = Instance.new("Part")
	torso.Name = "HumanoidRootPart"
	torso.Size = Vector3.new(2, 2, 1)
	torso.Color = Color3.fromRGB(30, 50, 90)
	torso.Position = root.Position + Vector3.new(math.random(-35, 35), 3, math.random(-35, 35))
	torso.Parent = npc

	local humanoid = Instance.new("Humanoid")
	humanoid.WalkSpeed = 18
	humanoid.MaxHealth = 100
	humanoid.Health = 100
	humanoid.Parent = npc
	npc.PrimaryPart = torso

	local targetPlayer = player
	task.delay(45, function()
		if npc.Parent then
			npc:Destroy()
		end
	end)

	RunService.Heartbeat:Connect(function()
		if npc.Parent == nil or targetPlayer.Character == nil then
			return
		end
		local targetRoot = targetPlayer.Character:FindFirstChild("HumanoidRootPart")
		if targetRoot then
			humanoid:MoveTo(targetRoot.Position)
			if (torso.Position - targetRoot.Position).Magnitude < 5 then
				local targetHumanoid = targetPlayer.Character:FindFirstChildOfClass("Humanoid")
				if targetHumanoid and targetHumanoid.Health > 0 then
					targetHumanoid:TakeDamage(8)
				end
			end
		end
	end)
end

local function setupPlayer(player)
	playerStates[player] = {
		cash = 500,
		wanted = 0,
		wantedUntil = 0,
		missionComplete = false,
	}

	player.CharacterAdded:Connect(function(character)
		task.wait(0.5)
		local humanoid = character:WaitForChild("Humanoid")
		humanoid.WalkSpeed = 16
		humanoid.Died:Connect(function()
			local state = playerStates[player]
			if state then
				state.cash = math.max(0, state.cash - 250)
				state.wanted = 0
			end
		end)
		sendState(player)
	end)

	sendState(player)
end

Players.PlayerAdded:Connect(setupPlayer)
for _, player in Players:GetPlayers() do
	setupPlayer(player)
end

Players.PlayerRemoving:Connect(function(player)
	playerStates[player] = nil
end)

actionRemote.OnServerEvent:Connect(function(player, action)
	local state = playerStates[player]
	if not state then
		return
	end

	if action == "Crime" then
		addHeat(player, Config.CrimeHeat)
	elseif action == "EnterMission" and missionActive then
		local character = player.Character
		local root = character and character:FindFirstChild("HumanoidRootPart")
		if root and (root.Position - missionMarker.Position).Magnitude < 12 then
			state.cash += Config.MissionReward
			state.missionComplete = true
			missionActive = false
			missionMarker.Transparency = 1
			sendState(player)
		end
	elseif action == "DismissWanted" then
		state.wanted = 0
		sendState(player)
	end
end)

task.spawn(function()
	while true do
		task.wait(1)
		for _, player in Players:GetPlayers() do
			local state = playerStates[player]
			if state and state.wanted > 0 then
				if os.clock() > state.wantedUntil then
					state.wanted -= 1
					state.wantedUntil = os.clock() + 12
					sendState(player)
				end

				local policeCount = 0
				for _, officer in policeFolder:GetChildren() do
					if officer:GetAttribute("TargetUserId") == player.UserId then
						policeCount += 1
					end
				end
				if policeCount < state.wanted then
					makePolice(player)
				end
			end
		end
	end
end)
