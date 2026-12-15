% Compare dm_02 against openEMS at 50 ohms.
params = jsondecode(fileread(fullfile(fileparts(mfilename('fullpath')), ...
    'results', 'dm_02', 'parameters.json')));
mm = 1e-3;
slot = params.slot_mm;
halfWidth = slot.width/2;
halfGap = slot.gap/2;
low = slot.bottom-halfGap;
high = slot.bottom+slot.height+halfGap;
% Trace the entire U slot as a single polygon.
vertices = [-halfWidth-halfGap, low; halfWidth+halfGap, low;
    halfWidth+halfGap, high; halfWidth-halfGap, high;
    halfWidth-halfGap, slot.bottom+halfGap; -halfWidth+halfGap, slot.bottom+halfGap;
    -halfWidth+halfGap, high; -halfWidth-halfGap, high];
patch = antenna.Rectangle('Length', params.patch_mm(1)*mm, ...
    'Width', params.patch_mm(2)*mm);
patch = patch - antenna.Polygon('Vertices', vertices*mm);
ground = antenna.Rectangle('Length', params.board_mm(1)*mm, ...
    'Width', params.board_mm(2)*mm);
substrate = dielectric('Name', 'FR4', 'EpsilonR', params.epsilon_r, ...
    'LossTangent', params.loss_tangent_at_1GHz, 'Thickness', params.substrate_mm*mm);
board = pcbStack;
board.BoardShape = ground;
board.BoardThickness = substrate.Thickness;
board.Layers = {patch, substrate, ground};
board.FeedLocations = [params.feed_mm(:).'*mm, 1, 3];
board.FeedDiameter = 1e-3;
frequency = [930,1090]*1e6;
if ~exist('edgeLengthsMm', 'var')
    edgeLengthsMm = [8, 6, 4, 3];
end
for maxEdgeMm = edgeLengthsMm
    fprintf('Meshing with maximum edge %g mm\n', maxEdgeMm);
    mesh(board, 'MaxEdgeLength', maxEdgeMm*mm);
    fprintf('Solving at 930 and 1090 MHz\n');
    z = impedance(board, frequency);
    gamma = (z - params.reference_ohm)./(z + params.reference_ohm);
    disp(table(frequency(:)/1e6, z(:), 20*log10(abs(gamma(:))), ...
        'VariableNames', {'MHz','Z_ohm','S11_dB'}));
end

